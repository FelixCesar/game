"""Caja de diálogo superpuesta: una línea cada vez; confirmar o atacar avanza."""

from collections.abc import Callable

import pygame

import settings as s
from src.scenes.base_scene import Scene

FONT_SIZE = 14
BOX_HEIGHT = 44
MARGIN = 8
CHARS_PER_SECOND = 60  # efecto máquina de escribir


class DialogScene(Scene):
    transparent = True

    def __init__(
        self, game, lines: list[str], on_close: Callable[[], None] | None = None
    ) -> None:
        super().__init__(game)
        self.lines = lines
        self.on_close = on_close
        self.index = 0
        self.shown = 0.0
        self.font = game.assets.font(None, FONT_SIZE)

    def update(self, dt: float) -> None:
        line = self.lines[self.index]
        self.shown = min(len(line), self.shown + CHARS_PER_SECOND * dt)
        inp = self.game.input
        if not (inp.pressed("confirm") or inp.pressed("attack")):
            return
        if self.shown < len(line):
            self.shown = len(line)  # primer toque: muestra la línea entera
            return
        self.index += 1
        self.shown = 0.0
        if self.index >= len(self.lines):
            self.game.scenes.pop()
            if self.on_close:
                self.on_close()

    def draw(self, surface: pygame.Surface) -> None:
        box = pygame.Rect(MARGIN, 0, surface.get_width() - 2 * MARGIN, BOX_HEIGHT)
        box.bottom = surface.get_height() - MARGIN
        surface.fill(s.COLOR_OUTLINE, box)
        pygame.draw.rect(surface, (255, 255, 255), box, 1)
        line = self.lines[self.index][: int(self.shown)]
        text = self.font.render(line, False, (255, 255, 255))
        surface.blit(text, (box.x + 6, box.y + 8))
        if self.shown >= len(self.lines[self.index]):
            hint = self.font.render("[Z]", False, s.COLOR_PIX_PLUME)
            pos = (box.right - hint.get_width() - 4, box.bottom - hint.get_height() - 2)
            surface.blit(hint, pos)
