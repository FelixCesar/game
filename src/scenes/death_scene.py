"""Muerte: ventana de error "player.exe dejó de funcionar" con Reintentar / Cerrar programa."""

import pygame

from src.scenes.base_scene import Scene
from src.ui.fake_window import FONT_SIZE, FakeWindow

BUTTONS = ("Reintentar", "Cerrar programa")


class DeathScene(Scene):
    transparent = True

    def __init__(self, game, level) -> None:
        super().__init__(game)
        self.level = level
        font = game.assets.font(None, FONT_SIZE)
        message = ["ERROR: player.exe dejó de funcionar."]
        self.window = FakeWindow(font, "player.exe", message, BUTTONS)

    def on_enter(self) -> None:
        self.game.audio.play_sfx("error.wav")

    def update(self, dt: float) -> None:
        choice = self.window.update(self.game.input)
        if choice == "Reintentar":
            self.game.scenes.pop()
            self.level.retry()
        elif choice == "Cerrar programa":
            self.game.scenes.pop()
            self.game.scenes.pop()

    def draw(self, surface: pygame.Surface) -> None:
        self.window.draw(surface, surface.get_rect().center)
