"""Murciélago: flota en onda seno y baja hacia Pix cuando lo ve. Ignora los tiles."""

import math

import pygame

import settings as s
from src.entities.enemies.enemy import Enemy


class Bat(Enemy):
    SPRITE = "bat"
    HP = s.BAT_HP
    SIZE = (12, 8)

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.home = pygame.Vector2(x, y)
        self.time = 0.0

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.time += dt
        to_player = pygame.Vector2(player.rect.center) - pygame.Vector2(self.rect.center)
        if 0 < to_player.length() < s.BAT_SIGHT:
            self.pos += to_player.normalize() * s.BAT_SWOOP_SPEED * dt
            self.facing = 1 if to_player.x > 0 else -1
        else:
            # vuelve a su sitio flotando
            wave = s.BAT_AMPLITUDE * math.sin(self.time * s.BAT_FREQUENCY * math.tau)
            goal = self.home + (0, wave)
            self.pos += (goal - self.pos) * min(1.0, 4 * dt)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
