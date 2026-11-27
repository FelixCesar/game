import pygame
import pytest

from general.core.game import Game
from general.ui.loading_art import LoadingArt


@pytest.mark.parametrize('ratio,filled,empty', ((0, False, True), (.5, True, True), (1, True, False)))
def test_progress_matches_completed_fraction(ratio, filled, empty):
    game = Game()
    art = LoadingArt(game.assets)
    surface = pygame.Surface((960, 540))
    art.draw(surface, None, ratio, 'Preparando el mundo', '', True, 0, True)
    assert (surface.get_at((70, 458))[:3] == (99, 236, 237)) is filled
    assert (surface.get_at((880, 458))[:3] == (49, 66, 84)) is empty
    pygame.quit()


def test_reduced_effects_are_stable_but_live_signal_is_animated():
    game = Game()
    art = LoadingArt(game.assets)
    surface = pygame.Surface((480, 270))
    def render(time, reduced):
        art.draw(surface, None, .5, 'Preparando el mundo', '', True, time, reduced)
        return pygame.image.tobytes(surface, 'RGB')
    assert render(0, True) == render(.8, True)
    assert render(0, False) != render(.8, False)
    pygame.quit()


def test_native_background_is_preserved_and_cached_for_both_render_sizes():
    game = Game()
    art = LoadingArt(game.assets)
    source = game.assets.image(LoadingArt.BACKGROUND)
    assert source.get_width() > 1400 and source.get_height() > 800
    before = pygame.image.tobytes(source, 'RGB')
    for size in ((480, 270), (1440, 810)):
        art.draw(pygame.Surface(size), source, .5, 'Preparando', '', True, 0, False)
    cached = tuple(art.backdrops.values())
    for size in ((480, 270), (1440, 810)):
        art.draw(pygame.Surface(size), source, .5, 'Preparando', '', True, .5, False)
    assert tuple(art.backdrops.values()) == cached
    assert before == pygame.image.tobytes(source, 'RGB')
    pygame.quit()
