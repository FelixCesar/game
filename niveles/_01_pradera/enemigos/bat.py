"""Murciélago: flota en onda seno y baja hacia Pix cuando lo ve. Ignora los tiles."""
from niveles._01_pradera import config as cfg

import math

import pygame

import settings as s
from general.entities.enemies.enemy import Enemy


class Bat(Enemy):
    DAMAGE = cfg.MURCIELAGO_DANO
    SPRITE = "bat"
    HP = cfg.MURCIELAGO_VIDA
    SIZE = cfg.MURCIELAGO_TAMANO

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.home = pygame.Vector2(x, y)
        self.time = 0.0
        self.approaching = False

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.time += dt
        to_player = pygame.Vector2(player.rect.center) - pygame.Vector2(self.rect.center)
        self.approaching = 0 < to_player.length() < cfg.MURCIELAGO_VISION
        if self.approaching:
            self.pos += to_player.normalize() * cfg.MURCIELAGO_PICADO_VELOCIDAD * dt
            self.facing = 1 if to_player.x > 0 else -1
        else:
            # vuelve a su sitio flotando
            wave = cfg.MURCIELAGO_AMPLITUD * math.sin(self.time * cfg.MURCIELAGO_FRECUENCIA * math.tau)
            goal = self.home + (0, wave)
            self.pos += (goal - self.pos) * min(1.0, 4 * dt)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
