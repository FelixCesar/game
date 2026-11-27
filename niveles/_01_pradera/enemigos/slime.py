"""Slime de 16 bits: patrulla entre dos puntos y se da la vuelta en los bordes."""
from niveles._01_pradera import config as cfg

import settings as s
from general.entities.enemies.enemy import Enemy


class Slime(Enemy):
    DAMAGE = cfg.BABA_DANO
    SPRITE = "slime"
    HP = cfg.BABA_VIDA
    SIZE = cfg.BABA_TAMANO

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.walk(dt, cfg.BABA_VELOCIDAD, tilemap)
