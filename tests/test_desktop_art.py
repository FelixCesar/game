"""Apariencia elegida al salir del juego y píxeles fuera de cuerpo e interacción."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.entities.character_art import draw_loose_pixels
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_crash_and_desktop_present_selected_sources_without_changing_physics(character):
    game = Game()
    game.save["character"] = character
    crash = CrashScene(game, game.surface)
    crash.step = "fall"
    before = crash.pix_pos.copy()
    assert crash.draw_presentation(game.presentation)
    assert crash.pix_pos == before
    assert crash.character == character
    assert crash.fall_frames[0][0][0].get_height() > 400
    desktop = DesktopScene(game)
    before = desktop.player.rect.copy()
    assert desktop.draw_presentation(game.presentation)
    assert desktop.player.rect == before and desktop.character == character
    assert desktop.animations["run"][0][0][0].get_height() > 300
    desktop.restart()
    assert desktop.draw_presentation(game.presentation)
    assert desktop.character == character
    pygame.quit()


@pytest.mark.parametrize("reduced", (False, True))
def test_loose_pixels_never_cover_body_or_protected_regions_and_stay_sparse(reduced):
    body = pygame.Rect(30, 20, 25, 40)
    blocked = pygame.Rect(24, 15, 4, 55)
    outputs = []
    for time in (0, .25, .5):
        surface = pygame.Surface((90, 80), pygame.SRCALPHA)
        draw_loose_pixels(surface, body, time, 1, reduced, (blocked,))
        assert pygame.mask.from_surface(surface.subsurface(body)).count() == 0
        assert pygame.mask.from_surface(surface.subsurface(blocked)).count() == 0
        assert 0 < pygame.mask.from_surface(surface).count() <= s.SUELTOS_PIXELES
        outputs.append(pygame.image.tobytes(surface, "RGBA"))
    assert (len(set(outputs)) == 1) == reduced
