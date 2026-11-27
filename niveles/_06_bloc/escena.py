"""Presentación propia del nivel; física y ciclo común en LevelScene."""
import logging
import pygame
import settings as s

log = logging.getLogger(__name__)


def draw_presentation(self, surface: pygame.Surface) -> bool:
    if self.notepad_art is None:
        from niveles._06_bloc.arte.notepad_art import NotepadArt
        try:
            self.notepad_art = NotepadArt(self.game.assets, self.game.save['character'])
        except (OSError, ValueError, pygame.error) as error:
            log.warning('Arte de Bloc de notas no disponible: %s', error)
            self.notepad_art = False
    if self.notepad_art is False:
        return False
    self.notepad_art.draw(surface, self)
    self.last_frame = pygame.transform.scale(surface, (s.ANCHO_INTERNO, s.ALTO_INTERNO))
    return True
