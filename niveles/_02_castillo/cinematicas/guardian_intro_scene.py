"""Confrontación con el Guardián antes de activar el combate real."""
from niveles._02_castillo import config as cfg

from math import pi

import pygame

import settings as s
from general.core import save
from general.entities.character_art import draw_character
from general.fx.digital_corruption import draw_signal_patch
from general.scenes.base_scene import Scene
from niveles._02_castillo.cinematicas.castle_entry_scene import _pulse
from general.ui.pov_arms import PovArms
from niveles._02_castillo.arte.guardian_art import GuardianArt

INK = '#080E1B'
PAPER = '#FFF1CC'
HAND_ROOTS = ((.025, 1.16), (.98, 1.07))


class GuardianIntroScene(Scene):
    DURATION = cfg.GUARDIAN_INTRODUCCION_ESCENA_DURACION
    MUSIC = cfg.GUARDIAN_INTRODUCCION_ESCENA_MUSICA
    MUSIC_AT = cfg.GUARDIAN_INTRODUCCION_ESCENA_MUSICA_INSTANTE
    FLAG = 'guardian_intro'
    BACKGROUND = 'art/cinematicas/guardian_arena_pov_v1.png'
    SOUNDS = ('castle_ambience.wav', 'castle_step.wav', 'lorem_armor.wav',
              'guardian_stamp.wav', 'guardian_challenge.wav', 'guardian_swing.wav')
    CUES = cfg.GUARDIAN_INTRODUCCION_ESCENA_SENALES

    def __init__(self, game, level, boss) -> None:
        super().__init__(game)
        self.level = level
        self.boss = boss
        self.time = 0.0
        self.channels = []
        self.ambience = None
        self.hands = PovArms(game.assets)
        self.background = game.assets.image(self.BACKGROUND)
        art = level.castle_art.guardian if level.castle_art else GuardianArt(game.assets)
        self.frames = []
        reference = art.frames[0][0].get_bounding_rect(min_alpha=200).h
        for image, pivot, _ in art.frames[:4]:
            bounds = image.get_bounding_rect(min_alpha=200)
            self.frames.append((image.subsurface(bounds), pivot - bounds.x, reference))
        self.lines = game.assets.dialog('guardian_intro')
        self.scaled = {}

    def _play(self, name: str, loops: int = 0):
        sound = self.game.assets.sound(f'sounds/{name}') if self.game.audio.enabled else None
        if sound:
            sound.set_volume(self.game.audio.sfx_volume)
            channel = sound.play(loops=loops)
            if channel:
                channel.set_volume(1)
                self.channels.append(channel)
            return channel

    def on_enter(self) -> None:
        self.game.audio.stop_music(fade_ms=180)
        self.ambience = self._play(self.SOUNDS[0], loops=-1)

    def on_exit(self) -> None:
        for channel in self.channels:
            channel.set_volume(1)
            channel.stop()
        self.channels.clear()
        self.ambience = None

    def _finish(self) -> None:
        if self.FLAG not in self.game.save['flags']:
            self.game.save['flags'].append(self.FLAG)
            save.write(self.game.save)
        self.boss.facing = -1 if self.level.player.rect.centerx < self.boss.rect.centerx else 1
        self.boss.activate()
        self.boss.slash_clock.start()
        self.level.player.vel.x = 0
        self.game.scenes.pop()
        self.game.audio.play_music(self.MUSIC)

    def update(self, dt: float) -> None:
        before = self.time
        self.time = min(self.DURATION, self.time + max(0, dt))
        if self.game.input.pressed('pause') or self.time >= self.DURATION - 1e-8:
            self._finish()
            return
        for at, name in self.CUES:
            if before < at <= self.time:
                self._play(name)
        if before < self.MUSIC_AT <= self.time:
            self.game.audio.play_music(self.MUSIC)
        if self.ambience:
            self.ambience.set_volume(max(0, min(1, (15.2 - self.time) / .8)))

    def _pose(self) -> int:
        if self.time < 1.8 and not self.game.reduce_effects:
            return int(self.time * 5) % 2
        if 7.4 <= self.time < 8.3:
            return 2
        if 8.3 <= self.time < 8.85:
            return 3
        return 0

    def _shot(self) -> tuple:
        if 2 <= self.time < 5 or 9.4 <= self.time < 12.4:
            return (184, 70, 160, 90)
        if 7.4 <= self.time < 8.3:
            return (205, 45, 170, 95.625)
        return (0, 0, 480, 270)

    def _label(self, surface, text, center, size, color=PAPER):
        scale = surface.get_width() / s.ANCHO_INTERNO
        font = self.game.assets.font(None, max(1, round(size * scale)))
        image = font.render(text, False, color)
        surface.blit(image, image.get_rect(center=(round(center[0] * scale),
                                                   round(center[1] * scale))))

    def draw(self, surface: pygame.Surface) -> None:
        self._render(surface)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        self._render(surface)
        return True

    def _render(self, surface: pygame.Surface) -> None:
        size = surface.get_size()
        shot = self._shot()
        key = (size, shot)
        if key not in self.scaled:
            if len(self.scaled) >= 6:
                self.scaled.clear()
            ratio = self.background.get_width() / s.ANCHO_INTERNO
            crop = pygame.Rect(*(round(value * ratio) for value in shot))
            self.scaled[key] = pygame.transform.scale(self.background.subsurface(crop), size)
        surface.blit(self.scaled[key], (0, 0))
        scale = size[0] / s.ANCHO_INTERNO
        camera_scale = size[0] / shot[2]
        phase = 0 if self.game.reduce_effects else int(self.time * 3) % 3
        for rect in ((341, 89, 7, 43), (313, 61, 30, 3), (346, 161, 18, 4)):
            x, y, width, height = rect
            patch = pygame.Rect(round((x - shot[0]) * camera_scale),
                                round((y - shot[1]) * camera_scale),
                                round(width * camera_scale), round(height * camera_scale))
            if not surface.get_rect().colliderect(patch):
                continue
            draw_signal_patch(surface, patch, 9, phase, 120)
        progress = min(1, self.time / 1.8)
        approach = 1 if self.game.reduce_effects else progress * progress * (3 - 2 * progress)
        draw_character(surface, self.frames[self._pose()],
                       ((342 - 82 * approach - shot[0]) * camera_scale,
                        (235 - shot[1]) * camera_scale), 146 * camera_scale, -1)
        if self._pose() == 3 and not self.game.reduce_effects:
            arc = pygame.Rect(*(round(value * scale) for value in (131, 115, 165, 73)))
            pygame.draw.arc(surface, '#FFF1CC', arc, pi * .65, pi * 1.5,
                            max(1, round(scale)))
        gesture = _pulse(self.time, 5, 5.4, 6.8, 7.3)
        guard = _pulse(self.time, 7.8, 8.3, 12.8, 13.8)
        if self.game.reduce_effects:
            gesture = float(5 <= self.time < 7.3)
            guard = float(8.3 <= self.time < 13.8)
        if shot[2] == 480:
            self.hands.draw(surface, 0, self.time, self.game.reduce_effects,
                            bottom=246 / 270, roots=HAND_ROOTS,
                            angles=(-4 - 5 * gesture, -3 + 14 * guard))
        if not self.game.reduce_effects and self.time > 17.5:
            fade = pygame.Surface(size)
            fade.fill(INK)
            fade.set_alpha(round(255 * min(1, (self.time - 17.5) / .5)))
            surface.blit(fade, (0, 0))
        for y in (0, 246):
            surface.fill(INK, (0, round(y * scale), size[0], round(24 * scale)))
        line = 0 if 2 <= self.time < 5 else 1 if 5 <= self.time < 7.4 else (
            2 if 9.4 <= self.time < 12.4 else None
        )
        if line is not None:
            self._label(surface, self.lines[line], (240, 254), 14)
        if 14.4 <= self.time < 17.5:
            self._label(surface, 'CROWN QUEST / CONTROL DE LÍMITES', (240, 30), 9, '#AFC9D7')
            self._label(surface, self.boss.NAME.upper(), (240, 48), 25)
        self._label(surface, 'Esc / Start: omitir', (425, 264), 8, '#9FB7C9')
