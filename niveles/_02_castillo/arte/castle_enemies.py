"""Guardia incompleto y antorcha: presentación sin alterar sus colisiones."""
from niveles._02_castillo import config as cfg

import pygame

import settings as s
from general.entities.character_art import draw_character
from niveles._02_castillo.enemigos.missing_guard import MissingGuard, SAME_ROW
from niveles._02_castillo.enemigos.torch import Torch


class CastleEnemiesArt:
    def __init__(self, assets):
        source = assets.image("art/enemigos/guardia_antorcha_fuente_v1.png")
        if source.get_size() != (2172, 724):
            raise ValueError("Fuente de guardia y antorcha incompatible")
        self.frames = tuple(source.subsurface((i * 362, 280, 362, 325)) for i in range(3)) + tuple(
            source.subsurface((i * 362, 50, 362, 540)) for i in range(3, 6))

    @staticmethod
    def warning(enemy, player):
        return (not player.dead and enemy.alive
                and abs(player.rect.bottom - enemy.rect.bottom) <= SAME_ROW
                and abs(player.rect.centerx - enemy.rect.centerx) <= cfg.GUARDIA_VISION + 32
                and (enemy.charge.active or enemy.rest.remaining <= .2))

    def draw(self, surface, enemy, player, offset, scale, reduce_effects):
        guard = isinstance(enemy, MissingGuard)
        warning = guard and self.warning(enemy, player)
        index = (2 if enemy.charge.active else int(warning)) if guard else (
            3 if reduce_effects else 3 + int(enemy.time * 8) % 3)
        # Los márgenes comunes conservan el apoyo entre poses de distinta silueta.
        height = 320 if guard else 510
        frame = (self.frames[index], 181, height)
        body = draw_character(surface, frame,
                              ((enemy.rect.centerx - offset[0]) * scale,
                               (enemy.rect.bottom - offset[1]) * scale),
                              enemy.rect.h * scale,
                              enemy.facing if guard else 1)
        if warning:
            center = (round((enemy.rect.centerx - offset[0]) * scale), body.top - round(3 * scale))
            radius = max(4, round(2 * scale))
            pygame.draw.polygon(surface, "#FFE08A", [(center[0], center[1] - radius),
                                (center[0] + radius, center[1]),
                                (center[0], center[1] + radius),
                                (center[0] - radius, center[1])])
        if isinstance(enemy, Torch):
            danger = pygame.Rect(round((enemy.rect.x - offset[0]) * scale),
                                 round((enemy.rect.y - offset[1]) * scale),
                                 round(enemy.rect.w * scale), round(enemy.rect.h * scale))
            for x, direction in ((danger.left, 1), (danger.right - 1, -1)):
                for y, vertical in ((danger.top, 1), (danger.bottom - 1, -1)):
                    length = max(2, round(scale))
                    pygame.draw.lines(surface, "#FFC75B", False,
                                      [(x + direction * length, y), (x, y),
                                       (x, y + vertical * length)], max(1, round(scale / 3)))
        return body
