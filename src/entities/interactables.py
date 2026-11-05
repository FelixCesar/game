"""Objetos del mapa con los que Pix interactúa: checkpoints, triggers, carteles y salidas."""

import pygame

import settings as s
from src.core.assets import Assets
from src.entities.entity import Animator, Entity


class Checkpoint(Entity):
    """Al tocarlo guarda la posición y rellena la vida (lo resuelve LevelScene)."""

    def __init__(self, x: float, y: float, assets: Assets | None = None) -> None:
        super().__init__(x, y, s.TILE_SIZE, s.TILE_SIZE)
        self.active = False
        if assets:
            self.animator = Animator(assets.image("sprites/checkpoint.png"))

    @property
    def respawn_point(self) -> tuple[float, float]:
        """Esquina superior izquierda de la hitbox de Pix apoyada en la base del disquete."""
        w, h = s.PLAYER_HITBOX
        return float(self.rect.centerx - w // 2), float(self.rect.bottom - h)

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        super().draw(surface, offset)
        if self.active:
            box = self.rect.move(-offset[0], -offset[1])
            pygame.draw.rect(surface, s.COLOR_GLITCH_GREEN, box, 1)


class Trigger:
    """Zona invisible que dispara `event` una sola vez cuando Pix entra."""

    def __init__(self, rect: pygame.Rect, event: str) -> None:
        self.rect = rect
        self.event = event
        self.fired = False


class Sign(Entity):
    """Cartel con texto de desarrollador; se lee con ↑ estando cerca."""

    def __init__(self, x: float, y: float, dialog_id: str, assets: Assets | None = None) -> None:
        super().__init__(x, y, s.TILE_SIZE, s.TILE_SIZE)
        self.dialog_id = dialog_id
        if assets:
            self.animator = Animator(assets.image("sprites/sign.png"))


class Exit:
    """Salida a `target` (id de nivel o escena). No funciona mientras quede un jefe vivo."""

    def __init__(self, rect: pygame.Rect, target: str) -> None:
        self.rect = rect
        self.target = target
