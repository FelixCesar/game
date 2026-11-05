"""Letra suelta del Bloc de Notas: salta como una rana hacia Pix."""

import settings as s
from src.core.timer import Timer
from src.entities.enemies.enemy import Enemy


class LooseLetter(Enemy):
    SPRITE = "letter"
    HP = s.LETTER_HP
    SIZE = (10, 12)

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.hop = Timer(s.LETTER_HOP_INTERVAL)
        self.hop.start()

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.hop.update(dt)
        grounded = self.vel.y == 0
        if grounded and not self.hop.active:
            self.facing = 1 if player.rect.centerx > self.rect.centerx else -1
            self.vel.update(self.facing * s.LETTER_HOP[0], s.LETTER_HOP[1])
            self.hop.start()
        if not grounded:
            self.move_x(self.vel.x * dt, tilemap)
        self.fall(dt, tilemap)
