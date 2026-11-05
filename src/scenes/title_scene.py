"""Menú principal: título NULL y opciones Jugar / Opciones / Salir."""

import pygame

import settings as s
from src.scenes.base_scene import Scene
from src.scenes.desktop_scene import DesktopScene
from src.scenes.level_scene import LevelScene
from src.scenes.options_scene import OptionsScene
from src.ui.menus import Menu

OPTIONS = ("Jugar", "Opciones", "Salir")
TITLE_SIZE = 64
OPTION_SIZE = 16
RGB_SPLIT = 2  # px de separación de color en el título


class TitleScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.title_font = game.assets.font(None, TITLE_SIZE)
        self.font = game.assets.font(None, OPTION_SIZE)
        self.menu = Menu(OPTIONS, self.font)

    def on_enter(self) -> None:
        self.game.audio.play_music("title.ogg")

    def update(self, dt: float) -> None:
        choice = self.menu.update(self.game.input)
        if choice:
            self._select(choice)

    def _select(self, option: str) -> None:
        if option == "Salir":
            self.game.quit()
        elif option == "Jugar":
            level = self.game.save["level"]
            if level == "desktop":
                self.game.scenes.push(DesktopScene(self.game))
                return
            if level not in s.LEVELS:
                level = s.LEVEL_ORDER[0]
            self.game.scenes.push(LevelScene(self.game, level))
        else:
            self.game.scenes.push(OptionsScene(self.game))

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_OUTLINE)
        cx = surface.get_width() // 2
        layers = (
            (s.COLOR_GLITCH_MAGENTA, -RGB_SPLIT),
            (s.COLOR_GLITCH_CYAN, RGB_SPLIT),
            ((255, 255, 255), 0),
        )
        for color, dx in layers:
            text = self.title_font.render(s.TITLE, False, color)
            surface.blit(text, text.get_rect(center=(cx + dx, 80)))
        self.menu.draw(surface, cx, 160)
