"""Clase base de todas las escenas."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from src.core.game import Game


class Scene:
    """Las escenas `transparent` (pausa, diálogos) dejan dibujar la escena de abajo."""

    transparent = False

    def __init__(self, game: Game) -> None:
        self.game = game

    def on_enter(self) -> None:
        pass

    def on_exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        pass

    # Atajos de debug (F2 / F5); las escenas de nivel los sobrescriben.
    def debug_next_level(self) -> None:
        pass

    def debug_reload(self) -> None:
        pass
