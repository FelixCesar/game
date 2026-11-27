"""Entrada al castillo: reja, pasillo subjetivo y primera anomalía, sin física."""
from niveles._02_castillo import config as cfg

from math import pi, sin

import pygame

import settings as s
from general.core import save
from general.fx.digital_corruption import draw_signal_patch
from general.scenes.base_scene import Scene
from general.ui.pov_arms import PovArms

INK = '#080E1B'
PAPER = '#FFF1CC'
HAND_ROOTS = ((.025, 1.16), (.98, 1.07))


def _pulse(time: float, start: float, peak: float, release: float, end: float) -> float:
    def smooth(a, b):
        value = max(0, min(1, (time - a) / (b - a)))
        return value * value * (3 - 2 * value)
    return smooth(start, peak) * (1 - smooth(release, end))


class CastleEntryScene(Scene):
    DURATION = cfg.CASTILLO_ENTRADA_ESCENA_DURACION
    NOTICE_AT = cfg.CASTILLO_ENTRADA_ESCENA_ADVERTENCIA_INSTANTE
    DETAIL_AT = cfg.CASTILLO_ENTRADA_ESCENA_DETALLE_INSTANTE
    REACH_AT = cfg.CASTILLO_ENTRADA_ESCENA_ALCANCE_INSTANTE
    ERROR_AT = cfg.CASTILLO_ENTRADA_ESCENA_ERROR_INSTANTE
    ERROR_END = cfg.CASTILLO_ENTRADA_ESCENA_ERROR_FIN
    DETAIL_END = cfg.CASTILLO_ENTRADA_ESCENA_DETALLE_FIN
    ARRIVAL_AT = cfg.CASTILLO_ENTRADA_ESCENA_LLEGADA_INSTANTE
    FLAG = 'castle_entry'
    SOURCES = ('art/cinematicas/castillo_entrada_exterior_v1.png',
               'art/cinematicas/castillo_reja_v1.png',
               'art/cinematicas/castillo_pasillo_pov_v1.png',
               'art/cinematicas/castillo_detalle_muro_v1.png')
    SOUNDS = ('castle_ambience.wav', 'castle_gate.wav', 'castle_step.wav', 'castle_signal.wav',
              'lorem_armor.wav')
    CUES = cfg.CASTILLO_ENTRADA_ESCENA_SENALES
    ARCH = pygame.Rect(190, 88, 100, 130)
    ARCH_POINTS = ((0, 130), (0, 45), (5, 31), (15, 17), (31, 8), (50, 0),
                   (68, 8), (84, 17), (95, 31), (100, 45), (100, 130))

    def __init__(self, game, level) -> None:
        super().__init__(game)
        self.level = level
        self.time = 0.0
        self.channels = []
        self.ambience = None
        self.hands = PovArms(game.assets)
        self.sources = tuple(game.assets.image(path) for path in self.SOURCES)
        gate = self.sources[1]
        self.gate = gate.subsurface(gate.get_bounding_rect(min_alpha=200))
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
        self.game.scenes.replace(self.level)
        self.level._play_level_music()

    def update(self, dt: float) -> None:
        before = self.time
        self.time = min(self.DURATION, self.time + max(0, dt))
        if self.game.input.pressed('pause') or self.time >= self.DURATION - 1e-8:
            self._finish()
            return
        for at, name in self.CUES:
            if before < at <= self.time:
                self._play(name)
        if self.ambience:
            quiet = _pulse(self.time, 6.25, 6.45, 10.8, self.DETAIL_END)
            self.ambience.set_volume(1 - .85 * quiet)
        if self.time >= self.ARRIVAL_AT and not self.game.reduce_effects and self.level.player.animator:
            self.level.player.animator.update(dt)

    def _layers(self, size: tuple[int, int]) -> tuple:
        if size not in self.scaled:
            if len(self.scaled) >= 2:
                self.scaled.clear()
            scale = size[0] / s.ANCHO_INTERNO
            rect = pygame.Rect(*(round(value * scale) for value in self.ARCH))
            mask = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.polygon(mask, 'white', [(round(x * scale), round(y * scale))
                                               for x, y in self.ARCH_POINTS])
            self.scaled[size] = (pygame.transform.scale(self.sources[0], size),
                                 pygame.transform.scale(self.sources[2], size),
                                 pygame.transform.scale(self.gate, rect.size), mask, rect,
                                 pygame.transform.scale(self.sources[3], size))
        return self.scaled[size]

    def _gate_progress(self) -> float:
        if self.game.reduce_effects:
            return float(self.time >= 1.8)
        progress = max(0, min(1, (self.time - .8) / 2))
        return progress * progress * (3 - 2 * progress)

    def _draw_gate(self, surface: pygame.Surface) -> None:
        _, _, image, mask, rect, _ = self._layers(surface.get_size())
        gate = pygame.Surface(rect.size, pygame.SRCALPHA)
        gate.blit(image, (0, -round(rect.h * self._gate_progress())))
        gate.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(gate, rect)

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
        outside, inside, _, _, _, _ = self._layers(surface.get_size())
        scale = surface.get_width() / s.ANCHO_INTERNO
        subtitle = ''
        if self.time < 3.4:
            surface.blit(outside, (0, 0))
            self._draw_gate(surface)
            self._lanterns(surface, ((151, 110), (328, 110)))
            if .35 <= self.time < 2.8:
                subtitle = '¿Habrá alguien dentro?'
        elif self.time < self.ARRIVAL_AT:
            if self.DETAIL_AT <= self.time < self.DETAIL_END:
                self._draw_detail(surface)
            else:
                surface.blit(inside, (0, 0))
                self._lanterns(surface, ((108, 112), (371, 112)))
                if self.NOTICE_AT <= self.time < 5.8:
                    patch = pygame.Rect(*(round(value * scale) for value in (356, 96, 27, 4)))
                    draw_signal_patch(surface, patch, 11, 0, 130)
            if 4 <= self.time < 5.3:
                subtitle = '¿Hola?'
            elif 5.6 <= self.time < 6.7:
                subtitle = 'Un momento...'
            elif 6.7 <= self.time < 8:
                subtitle = 'Esa piedra...'
            elif 9.7 <= self.time < 12.4:
                subtitle = '¿Lo he provocado yo?'
        else:
            if self.level.castle_art is None:
                self.level.draw_presentation(surface)
            if self.level.castle_art:
                self.level.castle_art.draw(surface, self.level, cinematic=True)
            else:
                logical = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO))
                self.level.draw(logical)
                pygame.transform.scale(logical, surface.get_size(), surface)
            if self.time >= 13.3:
                subtitle = 'CASTILLO SIN TERMINAR'
        if self.time < self.ARRIVAL_AT:
            self._draw_hands(surface)
        if not self.game.reduce_effects:
            fade = max(_pulse(self.time, 3.24, 3.4, 3.4, 3.58),
                       _pulse(self.time, 12.65, self.ARRIVAL_AT, self.ARRIVAL_AT, 12.98))
            if fade > 0:
                veil = pygame.Surface(surface.get_size())
                veil.fill(INK)
                veil.set_alpha(round(255 * fade))
                surface.blit(veil, (0, 0))
        for y in (0, 246):
            surface.fill(INK, (0, round(y * scale), surface.get_width(), round(24 * scale)))
        if subtitle:
            self._label(surface, subtitle, (240, 254), 14)
        self._label(surface, 'Esc / Start: omitir', (425, 264), 8, '#9FB7C9')

    def _draw_hands(self, surface: pygame.Surface) -> None:
        recoil, guard = self._reaction()
        reach = self._reach()
        walking = 0 if self.game.reduce_effects else (
            sin((self.time - 3.4) * 2 * pi) * .005 * _pulse(self.time, 3.4, 3.55, 4.8, 5.1)
        )
        roots = ((HAND_ROOTS[0][0] + .035 * reach, HAND_ROOTS[0][1] + .04 * recoil + walking),
                 (HAND_ROOTS[1][0], HAND_ROOTS[1][1] - .01 * guard + walking))
        self.hands.draw(surface, 0, self.time, self.game.reduce_effects, bottom=246 / 270,
                        roots=roots, angles=(-4 - 8 * recoil - 8 * reach, -3 + 16 * guard))

    def _reach(self) -> float:
        if self.game.reduce_effects:
            return float(7.8 <= self.time < self.ERROR_AT)
        return _pulse(self.time, self.REACH_AT, 8, self.ERROR_AT, 8.45)

    def _reaction(self) -> tuple[float, float]:
        if self.game.reduce_effects:
            return 0, float(8.5 <= self.time < 11.4)
        return (_pulse(self.time, 8.3, 8.55, 8.9, 9.4),
                _pulse(self.time, 8.4, 8.85, 10.6, 11.4))

    def _draw_detail(self, surface: pygame.Surface) -> None:
        detail = self._layers(surface.get_size())[5]
        surface.blit(detail, (0, 0))
        if not self.ERROR_AT <= self.time < self.ERROR_END:
            return
        scale = surface.get_width() / s.ANCHO_INTERNO
        if not self.game.reduce_effects:
            phase = int((self.time - self.ERROR_AT) * 6) % 3
            for index, y in enumerate((114, 135, 158)):
                strip = pygame.Rect(*(round(value * scale) for value in (231, y, 140, 9)))
                shift = (1 if (phase + index) % 2 else -1) * round(5 * scale)
                surface.blit(detail, strip.move(shift, 0), strip)
        patch = pygame.Rect(*(round(value * scale) for value in (252, 133, 96, 4)))
        phase = 0 if self.game.reduce_effects else int((self.time - self.ERROR_AT) * 5)
        draw_signal_patch(surface, patch, 11, phase, 135)

    def _lanterns(self, surface: pygame.Surface, positions: tuple) -> None:
        if self.game.reduce_effects:
            return
        scale = surface.get_width() / s.ANCHO_INTERNO
        phase = int(self.time * 7) % 3
        for index, (x, y) in enumerate(positions):
            height = 2 + (phase + index) % 3
            rect = pygame.Rect(round(x * scale), round((y - height) * scale),
                               max(1, round(scale)), round(height * scale))
            surface.fill('#FFF1AC', rect)
