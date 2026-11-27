"""Lista de opciones vertical navegable con ↑/↓ y confirmar."""

import pygame

import settings as s

SPACING = s.MENUS_ESPACIADO


class Menu:
    def __init__(self, options: tuple[str, ...], font: pygame.font.Font) -> None:
        self.options = options
        self.font = font
        self.index = 0

    def update(self, inp) -> str | None:
        """Devuelve la opción elegida este frame, o None."""
        if inp.pressed("up"):
            self.index = (self.index - 1) % len(self.options)
        if inp.pressed("down"):
            self.index = (self.index + 1) % len(self.options)
        return self.options[self.index] if inp.pressed("confirm") else None

    def draw(
        self,
        surface: pygame.Surface,
        center_x: int,
        top: int,
        color=s.COLOR_PIEDRA,
        selected_color=s.COLOR_PIX_PENACHO,
    ) -> None:
        for i, option in enumerate(self.options):
            selected = i == self.index
            label = f"> {option} <" if selected else option
            text = self.font.render(label, False, selected_color if selected else color)
            surface.blit(text, text.get_rect(center=(center_x, top + i * SPACING)))
