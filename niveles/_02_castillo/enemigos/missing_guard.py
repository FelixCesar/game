"""Guardia Missing: cubo rosa que patrulla y embiste cuando Pix está a 5 tiles."""
from niveles._02_castillo import config as cfg

import settings as s
from general.core.timer import Timer
from general.entities.enemies.enemy import Enemy

SAME_ROW = cfg.MAZMORRA_GUARDIA_MISMA_FILA


class MissingGuard(Enemy):
    DAMAGE = cfg.MAZMORRA_GUARDIA_DANO
    SPRITE = "missing_guard"
    HP = cfg.GUARDIA_VIDA
    SIZE = cfg.MAZMORRA_GUARDIA_TAMANO

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.charge = Timer(cfg.GUARDIA_EMBESTIDA_TIEMPO)
        self.rest = Timer(cfg.GUARDIA_DESCANSO_TIEMPO)

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.charge.update(dt)
        self.rest.update(dt)
        dx = player.rect.centerx - self.rect.centerx
        sees = abs(dx) <= cfg.GUARDIA_VISION and abs(player.rect.bottom - self.rect.bottom) <= SAME_ROW
        if sees and not self.charge.active and not self.rest.active:
            self.facing = 1 if dx > 0 else -1
            self.charge.start()
            self.rest.start(cfg.GUARDIA_EMBESTIDA_TIEMPO + cfg.GUARDIA_DESCANSO_TIEMPO)
        speed = cfg.GUARDIA_EMBESTIDA_VELOCIDAD if self.charge.active else cfg.GUARDIA_VELOCIDAD
        facing_before = self.facing
        self.walk(dt, speed, tilemap)
        if self.facing != facing_before:
            self.charge.stop()  # chocó con una pared o un borde
