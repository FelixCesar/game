"""Opciones de accesibilidad y cuarta pared (Sí/No). Se guardan en save.json al cambiarlas."""

import pygame

import settings as s
from src.core import save
from src.scenes.base_scene import Scene
from src.ui.menus import Menu

FONT_SIZE = 16
BACK = "Volver"
TOGGLES = (
    ("Reducir efectos", "reduce_effects"),
    ("Cuarta pared", "fourth_wall"),
    ("Captura del escritorio", "desktop_capture"),
)


class OptionsScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.font = game.assets.font(None, FONT_SIZE)
        self.menu = Menu(self._labels(), self.font)

    def _labels(self) -> tuple[str, ...]:
        toggles = (f"{label}: {'Sí' if self.game.option(key) else 'No'}" for label, key in TOGGLES)
        return (*toggles, BACK)

    def update(self, dt: float) -> None:
        if self.game.input.pressed("pause"):
            self.game.scenes.pop()
            return
        choice = self.menu.update(self.game.input)
        if choice == BACK:
            self.game.scenes.pop()
        elif choice:
            key = TOGGLES[self.menu.index][1]
            self.game.save["options"][key] = not self.game.option(key)
            save.write(self.game.save)
            self.menu.options = self._labels()

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_OUTLINE)
        cx = surface.get_width() // 2
        title = self.font.render("OPCIONES", False, (255, 255, 255))
        surface.blit(title, title.get_rect(center=(cx, 80)))
        self.menu.draw(surface, cx, 130)
