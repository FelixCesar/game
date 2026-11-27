"""Presentación propia del nivel; física y ciclo común en LevelScene."""
import logging
import pygame
import settings as s

log = logging.getLogger(__name__)


def draw_presentation(self, surface: pygame.Surface) -> bool:
    if self.castle_art is None:
        from niveles._02_castillo.arte.castle_art import CastleArt

        try:
            self.castle_art = CastleArt(self.game.assets, self.game.save["character"])
        except (OSError, ValueError, pygame.error) as error:
            log.warning("Arte de Castillo no disponible: %s", error)
            self.castle_art = False
    if self.castle_art is False:
        return False
    self.castle_art.draw(surface, self)
    self.last_frame = pygame.transform.scale(surface, (s.ANCHO_INTERNO, s.ALTO_INTERNO))
    return True
