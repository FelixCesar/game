"""Antorcha flotante: obstáculo que sube y baja y quema al contacto. La espada no la apaga."""
from niveles._02_castillo import config as cfg

import math

import settings as s
from general.entities.enemies.enemy import Enemy


class Torch(Enemy):
    DAMAGE = cfg.ANTORCHA_DANO
    SPRITE = "torch"
    SIZE = cfg.ANTORCHA_TAMANO
    INVULNERABLE = cfg.ANTORCHA_INVULNERABLE

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.base_y = y
        self.time = float(props.get("phase", x % 7))  # desfase para que no vayan sincronizadas

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.time += dt
        offset = cfg.ANTORCHA_AMPLITUD * math.sin(self.time * cfg.ANTORCHA_FRECUENCIA * math.tau)
        self.rect.y = round(self.base_y + offset)
