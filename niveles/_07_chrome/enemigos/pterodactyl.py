"""Pterodáctilo pixelado: vuela recto hacia la izquierda cuando Pix se acerca."""
from niveles._07_chrome import config as cfg

import settings as s
from general.entities.enemies.enemy import Enemy


class Pterodactyl(Enemy):
    DAMAGE = cfg.PTERODACTILO_DANO
    SPRITE = "pterodactyl"
    SIZE = cfg.PTERODACTILO_TAMANO

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.facing = -1
        self.awake = False
        self.lifetime = cfg.PTERODACTILO_PERSISTENCIA

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        if not self.awake:
            self.awake = abs(player.rect.centerx - self.rect.centerx) < cfg.PTERODACTILO_ACTIVACION
            return
        self.pos.x -= cfg.PTERODACTILO_VELOCIDAD * dt  # ignora los tiles: vuela
        self.rect.x = round(self.pos.x)
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
