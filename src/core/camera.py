"""Cámara que sigue a un objetivo con suavizado y respeta los límites del mapa."""

import pygame

import settings as s


class Camera:
    def __init__(self, world_w: int, world_h: int) -> None:
        self.world_w = world_w
        self.world_h = world_h
        self.pos = pygame.Vector2()

    def update(self, target: pygame.Rect, dt: float, snap: bool = False) -> None:
        goal = pygame.Vector2(
            target.centerx - s.INTERNAL_WIDTH / 2, target.centery - s.INTERNAL_HEIGHT / 2
        )
        self.pos += (goal - self.pos) * (1.0 if snap else min(1.0, s.CAMERA_SMOOTHING * dt))
        self.pos.x = max(0, min(self.pos.x, self.world_w - s.INTERNAL_WIDTH))
        self.pos.y = max(0, min(self.pos.y, self.world_h - s.INTERNAL_HEIGHT))

    @property
    def offset(self) -> tuple[int, int]:
        return round(self.pos.x), round(self.pos.y)
