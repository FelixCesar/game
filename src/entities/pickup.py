"""Coleccionables: corazón y fragmento de código </>."""

import math

import settings as s
from src.core.assets import Assets
from src.entities.entity import Animator, Entity

SIZE = 12


class Pickup(Entity):
    def __init__(self, x: float, y: float, kind: str, pickup_id: str, assets: Assets | None = None):
        super().__init__(x, y, SIZE, SIZE)
        self.kind = kind
        self.pickup_id = pickup_id
        self.base_y = y
        self.time = 0.0
        if assets:
            self.animator = Animator(assets.image(f"sprites/{kind}.png"))

    def update(self, dt: float) -> None:
        self.time += dt
        bob = s.PICKUP_BOB_AMPLITUDE * math.sin(self.time * s.PICKUP_BOB_SPEED)
        self.rect.y = round(self.base_y + bob)
