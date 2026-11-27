"""Aleteo detallado y aviso estable de la detección real del murciélago."""
from niveles._01_pradera import config as cfg

import pygame

import settings as s
from general.core.assets import Assets
from niveles._01_pradera.enemigos.bat import Bat


class BatArt:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        source = assets.image("art/enemigos/murcielago_fuente_v1.png")
        if source.get_size() != (2172, 724):
            raise ValueError("Fuente de murciélago incompatible")
        self.frames = tuple(source.subsurface((index * 543, 212, 543, 348)) for index in range(4))

    def draw(
        self, surface: pygame.Surface, enemy: Bat, offset: tuple[int, int],
        scale: float, player_dead: bool,
    ) -> pygame.Rect:
        image = self.frames[int(enemy.time * cfg.MURCIELAGO_ANIMACION_FOTOGRAMAS_SEGUNDO) % len(self.frames)]
        ratio = enemy.rect.h * scale / 256
        image = pygame.transform.scale(image, (max(1, round(543 * ratio)), max(1, round(348 * ratio))))
        pivot = round(271 * ratio)
        if enemy.facing < 0:
            image = pygame.transform.flip(image, True, False)
            pivot = image.get_width() - pivot
        body = image.get_rect(topleft=(
            round((enemy.rect.centerx - offset[0]) * scale) - pivot,
            round((enemy.rect.centery - offset[1]) * scale) - round(174 * ratio),
        ))
        surface.blit(image, body)
        if enemy.approaching and enemy.alive and not player_dead:
            self.draw_warning(surface, body, scale)
        return body

    def draw_warning(self, surface: pygame.Surface, body: pygame.Rect, scale: float) -> pygame.Rect:
        size = max(14, round(4 * scale))
        box = pygame.Rect(0, 0, size, size)
        box.midbottom = (body.centerx, body.top - 4)
        box.clamp_ip(surface.get_rect().inflate(-4, -4))
        points = (box.midtop, box.midright, box.midbottom, box.midleft)
        pygame.draw.polygon(surface, "#FFE08A", points)
        pygame.draw.polygon(surface, "#202433", points, 2)
        font = self.assets.font(None, max(12, round(size * .9)))
        text = font.render("!", False, "#202433")
        surface.blit(text, text.get_rect(center=box.center))
        return box
