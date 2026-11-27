"""HUD: corazones, fragmentos, barra de estabilidad y glitch equipado."""

import pygame

import settings as s

MARGIN = s.INTERFAZ_MARGEN
HEART_GAP = s.INTERFAZ_CORAZON_SEPARACION
FONT_SIZE = s.INTERFAZ_FUENTE_TAMANO
STABILITY_SIZE = s.INTERFAZ_ESTABILIDAD_TAMANO
GLITCH_SLOT = s.INTERFAZ_FALLO_RANURA
PANEL = '#101F30'
BORDER = '#385265'


class Hud:
    def __init__(self, assets) -> None:
        self.heart = assets.image("sprites/heart.png")
        self.empty_heart = self._empty(self.heart)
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
        panel = pygame.Rect(0, 0, 106 if stability is not None or glitch_name else 60, 27)
        surface.fill(PANEL, panel)
        pygame.draw.line(surface, BORDER, panel.topleft, panel.topright)
        pygame.draw.line(surface, BORDER, panel.bottomleft, panel.bottomright)
        x = MARGIN
        for i in range(s.VIDA_MAXIMA):
            heart = self.heart if i < hp else self.empty_heart
            surface.blit(heart, (x, MARGIN))
            x += heart.get_width() + HEART_GAP

        text = self.font.render(f"</> {fragments}/{total_fragments}", False, s.COLOR_PIX_PENACHO)
        counter = text.get_rect(topright=(surface.get_width() - MARGIN, MARGIN)).inflate(8, 6)
        surface.fill(PANEL, counter)
        pygame.draw.line(surface, BORDER, counter.bottomleft, counter.bottomright)
        surface.blit(text, (surface.get_width() - text.get_width() - MARGIN, MARGIN))

        bar = pygame.Rect(MARGIN, MARGIN + self.heart.get_height() + 3, *STABILITY_SIZE)
        unstable = stability is not None and stability < s.ESTABILIDAD_INESTABLE
        if stability is not None:
            surface.fill('#263E50', bar)
            fill = bar.copy()
            fill.w = round(bar.w * max(0, min(s.ESTABILIDAD_MAXIMO, stability)) / s.ESTABILIDAD_MAXIMO)
            surface.fill(s.COLOR_FALLO_MAGENTA if unstable else s.COLOR_FALLO_CIAN, fill)
            pygame.draw.rect(surface, BORDER, bar, 1)
            for division in range(1, 4):
                pygame.draw.line(surface, PANEL, (bar.x + bar.w * division // 4, bar.y),
                                 (bar.x + bar.w * division // 4, bar.bottom - 1))

        slot = pygame.Rect(bar.right + 3, bar.y - 4, GLITCH_SLOT, GLITCH_SLOT)
        if glitch_name:
            pygame.draw.rect(surface, s.COLOR_FALLO_MAGENTA if unstable else BORDER, slot, 1)
            symbol = self.font.render('!' if unstable else glitch_name[0].upper(), False,
                                      '#FFF1CC' if unstable else s.COLOR_FALLO_CIAN)
            surface.blit(symbol, symbol.get_rect(center=slot.center))
            label = self.font.render(glitch_name, False, s.COLOR_FALLO_VERDE)
            surface.blit(label, (slot.right + 2, slot.y + 2))

    @staticmethod
    def _empty(heart: pygame.Surface) -> pygame.Surface:
        """Corazón vacío: contorno visible de la silueta original."""
        empty = pygame.Surface(heart.get_size(), pygame.SRCALPHA)
        outline = pygame.mask.from_surface(heart).outline()
        if len(outline) > 1:
            pygame.draw.lines(empty, '#7C8E9B', True, outline, 1)
        return empty
