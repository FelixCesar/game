"""Pausa superpuesta: Continuar, Reiniciar nivel, Opciones, Salir al menú."""

import pygame

import settings as s
from src.core.timer import Timer
from src.scenes.base_scene import Scene
from src.ui.menus import Menu

OPTIONS = ("Continuar", "Reiniciar nivel", "Opciones", "Salir al menú")
DIM_ALPHA = 160
NOTICE_TIME = 1.5
FONT_SIZE = 16


class PauseScene(Scene):
    transparent = True

    def __init__(self, game, level) -> None:
        super().__init__(game)
        self.level = level
        self.font = game.assets.font(None, FONT_SIZE)
        self.menu = Menu(OPTIONS, self.font)
        self.notice = Timer(NOTICE_TIME)

    def update(self, dt: float) -> None:
        self.notice.update(dt)
        if self.game.input.pressed("pause"):
            self.game.scenes.pop()
            return
        choice = self.menu.update(self.game.input)
        if choice == "Continuar":
            self.game.scenes.pop()
        elif choice == "Reiniciar nivel":
            self.game.scenes.pop()
            self.level.restart()
        elif choice == "Opciones":
            self.notice.start()  # shortcut: las opciones llegan en la fase 4
        elif choice == "Salir al menú":
            self.game.scenes.pop()
            self.game.scenes.pop()

    def draw(self, surface: pygame.Surface) -> None:
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, DIM_ALPHA))
        surface.blit(dim, (0, 0))
        cx = surface.get_width() // 2
        title = self.font.render("PAUSA", False, (255, 255, 255))
        surface.blit(title, title.get_rect(center=(cx, 70)))
        frags = self.font.render(
            f"Fragmentos </>: {self.level.fragments_collected}/{self.level.fragments_total}",
            False,
            s.COLOR_PIX_PLUME,
        )
        surface.blit(frags, frags.get_rect(center=(cx, 92)))
        self.menu.draw(surface, cx, 130)
        if self.notice.active:
            text = self.font.render("En construcción", False, s.COLOR_GLITCH_GREEN)
            surface.blit(text, text.get_rect(center=(cx, 230)))
