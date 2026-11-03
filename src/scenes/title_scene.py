"""Menú principal: título NULL y opciones Jugar / Opciones / Salir."""

import pygame

import settings as s
from src.core.timer import Timer
from src.scenes.base_scene import Scene
from src.scenes.level_scene import LevelScene

OPTIONS = ("Jugar", "Opciones", "Salir")
NOTICE_TIME = 1.5
TITLE_SIZE = 64
OPTION_SIZE = 16
OPTION_SPACING = 18
RGB_SPLIT = 2  # px de separación de color en el título


class TitleScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.index = 0
        self.notice = Timer(NOTICE_TIME)
        self.title_font = game.assets.font(None, TITLE_SIZE)
        self.font = game.assets.font(None, OPTION_SIZE)

    def on_enter(self) -> None:
        self.game.audio.play_music("title.ogg")

    def update(self, dt: float) -> None:
        self.notice.update(dt)
        inp = self.game.input
        if inp.pressed("up"):
            self.index = (self.index - 1) % len(OPTIONS)
        if inp.pressed("down"):
            self.index = (self.index + 1) % len(OPTIONS)
        if inp.pressed("confirm"):
            self._select(OPTIONS[self.index])

    def _select(self, option: str) -> None:
        if option == "Salir":
            self.game.quit()
        elif option == "Jugar":
            # shortcut: abre el mapa de pruebas; pasa a level1 en la fase 5
            self.game.scenes.push(LevelScene(self.game, "test"))
        else:
            # shortcut: Opciones se conecta en la fase 4
            self.notice.start()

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
        for i, option in enumerate(OPTIONS):
            selected = i == self.index
            label = f"> {option} <" if selected else option
            color = s.COLOR_PIX_PLUME if selected else s.COLOR_STONE
            text = self.font.render(label, False, color)
            surface.blit(text, text.get_rect(center=(cx, 160 + i * OPTION_SPACING)))
        if self.notice.active:
            text = self.font.render("En construcción", False, s.COLOR_GLITCH_GREEN)
            surface.blit(text, text.get_rect(center=(cx, 245)))
