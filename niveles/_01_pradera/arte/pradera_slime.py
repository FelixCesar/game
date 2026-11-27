"""Slime detallado: las poses no modifican vida, patrulla ni contacto."""
from niveles._01_pradera import config as cfg

import pygame

import settings as s
from general.core.assets import Assets
from general.entities.character_art import draw_character
from niveles._01_pradera.enemigos.slime import Slime


class SlimeArt:
    def __init__(self, assets: Assets) -> None:
        source = assets.image("art/enemigos/slime_fuente_v1.png")
        if source.get_size() != (2172, 724):
            raise ValueError("Fuente de slime incompatible")
        self.frames = tuple(
            (source.subsurface((index * 362, 370, 362, 213)), 181, 213)
            for index in range(6)
        )

    def draw(
        self, surface: pygame.Surface, enemy: Slime, offset: tuple[int, int],
        scale: float, time: float,
    ) -> pygame.Rect:
        index = 3 if enemy.flash.active else int(time * cfg.BABA_ANIMACION_FOTOGRAMAS_SEGUNDO) % 3
        feet = ((enemy.rect.centerx - offset[0]) * scale,
                (enemy.rect.bottom - offset[1]) * scale)
        return draw_character(surface, self.frames[index], feet, enemy.rect.h * scale, enemy.facing)

    def draw_defeat(
        self, surface: pygame.Surface, rect: pygame.Rect, remaining: float, facing: int,
        offset: tuple[int, int], scale: float,
    ) -> None:
        progress = 1 - remaining / cfg.BABA_DERROTA_TIEMPO
        index = max(3, min(5, 3 + int(progress * 3)))
        feet = ((rect.centerx - offset[0]) * scale, (rect.bottom - offset[1]) * scale)
        draw_character(surface, self.frames[index], feet, rect.h * scale, facing)
