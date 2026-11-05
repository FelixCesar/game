"""Cámara que sigue a un objetivo con suavizado y respeta los límites del mapa."""

import pygame

import settings as s


class Camera:
    def __init__(self, world_w: int, world_h: int) -> None:
        self.world_w = world_w
        self.world_h = world_h
        self.pos = pygame.Vector2()
        self.bounds = pygame.Rect(0, 0, world_w, world_h)  # se reduce a la arena en los jefes

    def update(self, target: pygame.Rect, dt: float, snap: bool = False) -> None:
        goal = pygame.Vector2(
            target.centerx - s.INTERNAL_WIDTH / 2, target.centery - s.INTERNAL_HEIGHT / 2
        )
        self.pos += (goal - self.pos) * (1.0 if snap else min(1.0, s.CAMERA_SMOOTHING * dt))
        b = self.bounds
        self.pos.x = max(b.left, min(self.pos.x, b.right - s.INTERNAL_WIDTH))
        self.pos.y = max(b.top, min(self.pos.y, b.bottom - s.INTERNAL_HEIGHT))

    @property
    def offset(self) -> tuple[int, int]:
        return round(self.pos.x), round(self.pos.y)
