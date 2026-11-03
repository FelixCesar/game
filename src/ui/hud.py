"""HUD: corazones, fragmentos, barra de estabilidad y glitch equipado."""

import pygame

import settings as s

MARGIN = 4
HEART_GAP = 2
FONT_SIZE = 12
STABILITY_SIZE = (60, 5)
GLITCH_SLOT = 14


class Hud:
    def __init__(self, assets) -> None:
        self.heart = assets.image("sprites/heart.png")
        self.font = assets.font(None, FONT_SIZE)

    def draw(
        self,
        surface: pygame.Surface,
        hp: int,
        fragments: int,
        total_fragments: int,
        stability: float | None = None,
        glitch_name: str | None = None,
    ) -> None:
        """`stability` y `glitch_name` en None dejan su espacio vacío (antes de tener glitches)."""
        x = MARGIN
        for i in range(s.MAX_HEARTS):
            heart = self.heart if i < hp else self._empty(self.heart)
            surface.blit(heart, (x, MARGIN))
            x += heart.get_width() + HEART_GAP

        text = self.font.render(f"</> {fragments}/{total_fragments}", False, s.COLOR_PIX_PLUME)
        surface.blit(text, (surface.get_width() - text.get_width() - MARGIN, MARGIN))

        bar = pygame.Rect(MARGIN, MARGIN + self.heart.get_height() + 3, *STABILITY_SIZE)
        if stability is not None:
            fill = bar.copy()
            fill.w = round(bar.w * stability / s.STABILITY_MAX)
            unstable = stability < s.STABILITY_UNSTABLE
            surface.fill(s.COLOR_GLITCH_MAGENTA if unstable else s.COLOR_GLITCH_CYAN, fill)
        pygame.draw.rect(surface, s.COLOR_OUTLINE, bar, 1)

        slot = pygame.Rect(bar.right + 3, bar.y - 4, GLITCH_SLOT, GLITCH_SLOT)
        pygame.draw.rect(surface, s.COLOR_OUTLINE, slot, 1)
        if glitch_name:
            label = self.font.render(glitch_name, False, s.COLOR_GLITCH_GREEN)
            surface.blit(label, (slot.right + 2, slot.y + 2))

    @staticmethod
    def _empty(heart: pygame.Surface) -> pygame.Surface:
        """Corazón vacío: la misma silueta en gris oscuro."""
        empty = heart.copy()
        empty.fill(s.COLOR_OUTLINE, special_flags=pygame.BLEND_RGB_MIN)
        return empty
