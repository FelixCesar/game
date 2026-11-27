"""Última advertencia del Guardián, antes de volver a la salida del castillo."""
from niveles._02_castillo import config as cfg

import pygame

from general.core import save
from general.entities.character_art import draw_character
from general.fx.digital_corruption import draw_signal_patch
from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene, HAND_ROOTS, INK
from niveles._02_castillo.arte.guardian_art import GuardianArt


class GuardianDefeatScene(GuardianIntroScene):
    DURATION = cfg.GUARDIAN_DERROTA_ESCENA_DURACION
    FLAG = 'guardian_defeat'
    MUSIC_AT = cfg.GUARDIAN_DERROTA_ESCENA_MUSICA_INSTANTE
    SOUNDS = ('castle_ambience.wav', 'guardian_stamp.wav', 'lorem_armor.wav', 'castle_signal.wav')
    CUES = cfg.GUARDIAN_DERROTA_ESCENA_SENALES

    def __init__(self, game, level, boss):
        super().__init__(game, level, boss)
        self.finished = False
        art = level.castle_art.guardian if level.castle_art else GuardianArt(game.assets)
        reference = art.frames[0][0].get_bounding_rect(min_alpha=200).h
        self.frames = []
        for image, pivot, _ in (art.frames[0], art.frames[6], art.frames[7]):
            bounds = image.get_bounding_rect(min_alpha=200)
            self.frames.append((image.subsurface(bounds), pivot - bounds.x, reference))
        self.lines = game.assets.dialog('guardian_defeat')

    def _finish(self):
        if self.finished:
            return
        self.finished = True
        if self.FLAG not in self.game.save['flags']:
            self.game.save['flags'].append(self.FLAG)
            save.write(self.game.save)
        self.level.guardian_defeats.clear()
        self.level.player.vel.x = 0
        self.game.scenes.pop()
        self.level._play_level_music()

    def _render(self, surface):
        size = surface.get_size()
        if size not in self.scaled:
            if len(self.scaled) >= 2:
                self.scaled.clear()
            self.scaled[size] = pygame.transform.scale(self.background, size)
        surface.blit(self.scaled[size], (0, 0))
        scale = size[0] / 480
        phase = 0 if self.game.reduce_effects else int(self.time * 3) % 3
        for rect in ((341, 89, 7, 43), (313, 61, 30, 3), (346, 161, 18, 4)):
            draw_signal_patch(surface, pygame.Rect(*(round(v * scale) for v in rect)), 9, phase, 120)
        # Se conserva el tamaño del cuerpo original, no se estira la pose arrodillada.
        pose = 0 if self.time < .55 else 1 if self.time < 6.7 else 2
        draw_character(surface, self.frames[pose], (260 * scale, 235 * scale), 146 * scale, -1)
        if self.time >= 8.1:
            draw_signal_patch(surface, pygame.Rect(round(235 * scale), round(204 * scale),
                                                  round(83 * scale), round(6 * scale)),
                              11, phase, 150)
        guard = max(0, 1 - self.time / 1.3) if not self.game.reduce_effects else 0
        self.hands.draw(surface, 0, self.time, self.game.reduce_effects,
                        bottom=246 / 270, roots=HAND_ROOTS, angles=(-4, -3 + 14 * guard))
        for y in (0, 246):
            surface.fill(INK, (0, round(y * scale), size[0], round(24 * scale)))
        line = 0 if 1.4 <= self.time < 4 else 1 if 4 <= self.time < 6.5 else (
            2 if 7.4 <= self.time < 10.3 else None)
        if line is not None:
            self._label(surface, self.lines[line], (240, 254), 14)
        if self.time >= 10.3:
            self._label(surface, 'La entrada a la mazmorra', (240, 32), 18)
        self._label(surface, 'Esc / Start: omitir', (425, 264), 8, '#9FB7C9')
