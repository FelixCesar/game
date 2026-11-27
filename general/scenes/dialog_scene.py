"""Caja de diálogo superpuesta: una línea cada vez; confirmar o atacar avanza."""

from collections.abc import Callable

import pygame

import settings as s
from general.scenes.base_scene import Scene

FONT_SIZE = s.DIALOGO_ESCENA_FUENTE_TAMANO
BOX_HEIGHT = s.DIALOGO_ESCENA_CAJA_ALTO
MARGIN = s.DIALOGO_ESCENA_MARGEN
CHARS_PER_SECOND = s.DIALOGO_ESCENA_CARACTERES_POR_SEGUNDO


class DialogScene(Scene):
    transparent = True

    def __init__(
        self, game, lines: list[str], on_close: Callable[[], None] | None = None
    ) -> None:
        super().__init__(game)
        self.lines = lines or ['']
        self.on_close = on_close
        self.index = 0
        self.shown = 0.0
        self.font = game.assets.font(None, FONT_SIZE)
        self.page = 0
        self.closed = False
        rows_per_page = max(1, (BOX_HEIGHT - 12 - self.font.get_height()) // self.font.get_linesize())
        self.pages = []
        for line in self.lines:
            rows = self._wrap(line, s.ANCHO_INTERNO - 2 * MARGIN - 12)
            self.pages.append(['\n'.join(rows[start:start + rows_per_page])
                               for start in range(0, len(rows), rows_per_page)])

    def _wrap(self, text: str, width: int) -> list[str]:
        rows = []
        for paragraph in text.split('\n'):
            pending = ''
            for char in paragraph:
                pending += char
                while len(pending) > 1 and self.font.size(pending)[0] > width:
                    space = pending.rfind(' ', 0, len(pending) - 1)
                    cut = space if space > 0 else len(pending) - 1
                    rows.append(pending[:cut])
                    pending = pending[cut + 1:] if space > 0 else pending[cut:]
            rows.append(pending.rstrip())
        return rows

    def update(self, dt: float) -> None:
        if self.closed:
            return
        line = self.pages[self.index][self.page]
        self.shown = min(len(line), self.shown + CHARS_PER_SECOND * dt)
        inp = self.game.input
        if not (inp.pressed("confirm") or inp.pressed("attack")):
            return
        if self.shown < len(line):
            self.shown = len(line)  # primer toque: muestra la línea entera
            return
        self.shown = 0.0
        if self.page + 1 < len(self.pages[self.index]):
            self.page += 1
            return
        self.page = 0
        self.index += 1
        if self.index >= len(self.lines):
            self.closed = True
            self.game.scenes.pop()
            if self.on_close:
                self.on_close()

    def draw(self, surface: pygame.Surface) -> None:
        box = pygame.Rect(MARGIN, 0, surface.get_width() - 2 * MARGIN, BOX_HEIGHT)
        box.bottom = surface.get_height() - MARGIN
        surface.fill(s.COLOR_CONTORNO, box)
        pygame.draw.rect(surface, (255, 255, 255), box, 1)
        page = self.pages[self.index][self.page]
        for row, line in enumerate(page[:int(self.shown)].split('\n')):
            text = self.font.render(line, False, (255, 255, 255))
            surface.blit(text, (box.x + 6, box.y + 8 + row * self.font.get_linesize()))
        if self.shown >= len(page):
            hint = self.font.render("Enter / A", False, s.COLOR_PIX_PENACHO)
            pos = (box.right - hint.get_width() - 4, box.bottom - hint.get_height() - 2)
            surface.blit(hint, pos)
