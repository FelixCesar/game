"""Presentación propia del nivel; física y ciclo común en LevelScene."""
import logging
import pygame
import settings as s

log = logging.getLogger(__name__)


def draw_presentation(self, surface: pygame.Surface) -> bool:
    if self.pradera_art is None:
        from niveles._01_pradera.arte.pradera_art import PraderaArt

        try:
            self.pradera_art = PraderaArt(
                self.game.assets, self.tilemap, self.game.save["character"]
            )
        except (OSError, ValueError, pygame.error) as error:
            log.warning("Arte de Pradera no disponible; se usa el render básico: %s", error)
            self.pradera_art = False
    if self.pradera_art is False:
        return False
    self.pradera_art.draw(surface, self)
    return True
