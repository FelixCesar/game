"""Ventanas estilo Windows dibujadas por código: barra de título, mensaje y botones (← → elige)."""

import pygame

import settings as s

TITLE_BAR = 14
PADDING = 8
LINE_GAP = 2
BUTTON_SIZE = (84, 16)
BUTTON_GAP = 8
FONT_SIZE = 14
CLOSE_BOX = 10


class FakeWindow:
    def __init__(
        self, font: pygame.font.Font, title: str, lines: list[str], buttons: tuple[str, ...]
    ) -> None:
        self.font = font
        self.title = title
        self.lines = lines
        self.buttons = buttons
        self.index = 0

    def update(self, inp) -> str | None:
        """Devuelve el botón pulsado este frame, o None."""
        if inp.pressed("left"):
            self.index = (self.index - 1) % len(self.buttons)
        if inp.pressed("right"):
            self.index = (self.index + 1) % len(self.buttons)
        return self.buttons[self.index] if inp.pressed("confirm") else None

    def size(self) -> tuple[int, int]:
        text_w = max(self.font.size(line)[0] for line in self.lines)
        buttons_w = len(self.buttons) * (BUTTON_SIZE[0] + BUTTON_GAP) - BUTTON_GAP
        line_h = self.font.get_height() + LINE_GAP
        w = max(text_w, buttons_w) + 2 * PADDING
        h = TITLE_BAR + PADDING + len(self.lines) * line_h + PADDING + BUTTON_SIZE[1] + PADDING
        return w, h

    def draw(self, surface: pygame.Surface, center: tuple[int, int]) -> pygame.Rect:
        box = pygame.Rect((0, 0), self.size())
        box.center = center
        surface.fill(s.COLOR_WINDOW, box)
        surface.fill(s.COLOR_WIN_BLUE, (box.x, box.y, box.w, TITLE_BAR))
        pygame.draw.rect(surface, s.COLOR_WINDOW_BORDER, box, 1)
        title = self.font.render(self.title, False, (255, 255, 255))
        surface.blit(title, (box.x + 4, box.y + 1))
        close = pygame.Rect(box.right - CLOSE_BOX - 2, box.y + 2, CLOSE_BOX, CLOSE_BOX)
        surface.fill((0xC4, 0x2B, 0x1C), close)  # la "X" roja de cerrar

        y = box.y + TITLE_BAR + PADDING
        for line in self.lines:
            text = self.font.render(line, False, s.COLOR_TEXT)
            surface.blit(text, (box.x + PADDING, y))
            y += self.font.get_height() + LINE_GAP

        bw, bh = BUTTON_SIZE
        x = box.right - PADDING - len(self.buttons) * (bw + BUTTON_GAP) + BUTTON_GAP
        for i, label in enumerate(self.buttons):
            button = pygame.Rect(x, box.bottom - PADDING - bh, bw, bh)
            selected = i == self.index
            surface.fill(s.COLOR_WIN_BLUE if selected else (0xE1, 0xE1, 0xE1), button)
            pygame.draw.rect(surface, s.COLOR_WINDOW_BORDER, button, 1)
            color = (255, 255, 255) if selected else s.COLOR_TEXT
            text = self.font.render(label, False, color)
            surface.blit(text, text.get_rect(center=button.center))
            x += bw + BUTTON_GAP
        return box
