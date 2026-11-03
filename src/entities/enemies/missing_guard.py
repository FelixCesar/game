"""Guardia Missing: cubo rosa que patrulla y embiste cuando Pix está a 5 tiles."""

import settings as s
from src.core.timer import Timer
from src.entities.enemies.enemy import Enemy

SAME_ROW = s.TILE_SIZE  # diferencia de altura máxima para "ver" a Pix


class MissingGuard(Enemy):
    SPRITE = "missing_guard"
    HP = s.GUARD_HP
    SIZE = (14, 14)

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.charge = Timer(s.GUARD_CHARGE_TIME)
        self.rest = Timer(s.GUARD_REST_TIME)

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.charge.update(dt)
        self.rest.update(dt)
        dx = player.rect.centerx - self.rect.centerx
        sees = abs(dx) <= s.GUARD_SIGHT and abs(player.rect.bottom - self.rect.bottom) <= SAME_ROW
        if sees and not self.charge.active and not self.rest.active:
            self.facing = 1 if dx > 0 else -1
            self.charge.start()
            self.rest.start(s.GUARD_CHARGE_TIME + s.GUARD_REST_TIME)
        speed = s.GUARD_CHARGE_SPEED if self.charge.active else s.GUARD_SPEED
        facing_before = self.facing
        self.walk(dt, speed, tilemap)
        if self.facing != facing_before:
            self.charge.stop()  # chocó con una pared o un borde
