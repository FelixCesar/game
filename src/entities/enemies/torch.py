"""Antorcha flotante: obstáculo que sube y baja y quema al contacto. La espada no la apaga."""

import math

import settings as s
from src.entities.enemies.enemy import Enemy


class Torch(Enemy):
    SPRITE = "torch"
    SIZE = (10, 12)
    INVULNERABLE = True

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.base_y = y
        self.time = float(props.get("phase", x % 7))  # desfase para que no vayan sincronizadas

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.time += dt
        offset = s.TORCH_AMPLITUDE * math.sin(self.time * s.TORCH_FREQUENCY * math.tau)
        self.rect.y = round(self.base_y + offset)
