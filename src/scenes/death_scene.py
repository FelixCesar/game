"""Muerte: ventana de error "player.exe dejó de funcionar" con Reintentar / Cerrar programa."""

import pygame

import settings as s
from src.scenes.base_scene import Scene
from src.ui.menus import Menu

OPTIONS = ("Reintentar", "Cerrar programa")
WINDOW_SIZE = (260, 110)
TITLE_BAR = 14
FONT_SIZE = 14


class DeathScene(Scene):
    transparent = True

    def __init__(self, game, level) -> None:
        super().__init__(game)
        self.level = level
        self.font = game.assets.font(None, FONT_SIZE)
        self.menu = Menu(OPTIONS, self.font)

    def on_enter(self) -> None:
        self.game.audio.play_sfx("error.wav")

    def update(self, dt: float) -> None:
        choice = self.menu.update(self.game.input)
        if choice == "Reintentar":
            self.game.scenes.pop()
            self.level.retry()
        elif choice == "Cerrar programa":
            self.game.scenes.pop()
            self.game.scenes.pop()

    def draw(self, surface: pygame.Surface) -> None:
        # shortcut: ventana dibujada a mano; pasa a ui/fake_window.py en la fase 6
        box = pygame.Rect((0, 0), WINDOW_SIZE)
        box.center = surface.get_rect().center
        surface.fill(s.COLOR_WINDOW, box)
        surface.fill(s.COLOR_WIN_BLUE, (box.x, box.y, box.w, TITLE_BAR))
        pygame.draw.rect(surface, s.COLOR_WINDOW_BORDER, box, 1)
        title = self.font.render("player.exe", False, (255, 255, 255))
        surface.blit(title, (box.x + 4, box.y + 2))
        msg = self.font.render("ERROR: player.exe dejó de funcionar", False, s.COLOR_TEXT)
        surface.blit(msg, msg.get_rect(center=(box.centerx, box.y + 34)))
        self.menu.draw(
            surface, box.centerx, box.y + 64, color=s.COLOR_TEXT, selected_color=s.COLOR_WIN_BLUE
        )
