"""Slime de 16 bits: patrulla entre dos puntos y se da la vuelta en los bordes."""

import settings as s
from src.entities.enemies.enemy import Enemy


class Slime(Enemy):
    SPRITE = "slime"
    HP = s.SLIME_HP
    SIZE = (14, 10)

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.walk(dt, s.SLIME_SPEED, tilemap)
