"""Cactus de Sin Conexión: obstáculo que no se puede romper. Los que tira el dinosaurio caen."""
from niveles._07_chrome import config as cfg

import settings as s
from general.entities.enemies.enemy import Enemy


class Cactus(Enemy):
    DAMAGE = cfg.CACTUS_DANO
    SPRITE = "cactus"
    SIZE = cfg.CACTUS_TAMANO
    INVULNERABLE = cfg.CACTUS_INVULNERABLE

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        lifetime = props.get("lifetime")
        self.lifetime = float(lifetime) if lifetime else None

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.fall(dt, tilemap)
        if self.lifetime is not None:
            self.lifetime -= dt
            if self.lifetime <= 0:
                self.alive = False


def falling_cactus(x: float, y: float, assets=None) -> Cactus:
    return Cactus(x, y, {"lifetime": cfg.CACTUS_PERSISTENCIA}, assets)
