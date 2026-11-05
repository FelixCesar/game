"""Pterodáctilo pixelado: vuela recto hacia la izquierda cuando Pix se acerca."""

import settings as s
from src.entities.enemies.enemy import Enemy


class Pterodactyl(Enemy):
    SPRITE = "pterodactyl"
    SIZE = (14, 10)

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.facing = -1
        self.awake = False
        self.lifetime = s.PTERO_LIFETIME

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        if not self.awake:
            self.awake = abs(player.rect.centerx - self.rect.centerx) < s.PTERO_WAKE
            return
        self.pos.x -= s.PTERO_SPEED * dt  # ignora los tiles: vuela
        self.rect.x = round(self.pos.x)
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
