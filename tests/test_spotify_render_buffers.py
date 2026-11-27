import pygame
import pytest

from general.core.game import Game
from general.scenes.levels import open_level


@pytest.mark.parametrize('level_id', ['spotify', 'word', 'excel', 'recycle'])
def test_reused_overlay_matches_uncached_pixels_without_full_size_allocations(monkeypatch, level_id):
    game = Game()
    level = open_level(game, level_id)
    game.scenes.push(level)
    level.draw_presentation(game.presentation)
    scale = pygame.transform.scale
    allocations = []

    def track(source, size, destination=None):
        if source.get_size() == (480, 270) and tuple(size) == game.presentation.get_size() and destination is None:
            allocations.append(size)
        return scale(source, size, destination) if destination is not None else scale(source, size)

    monkeypatch.setattr(pygame.transform, 'scale', track)
    before = (level.time, level.player.rect.copy(), list(game.save['flags']))
    level.draw_presentation(game.presentation)
    cached = pygame.image.tobytes(game.presentation, 'RGB')
    assert not allocations
    monkeypatch.setattr(pygame.transform, 'scale', lambda source, size, destination=None: scale(source, size))
    level.draw_presentation(game.presentation)
    assert cached == pygame.image.tobytes(game.presentation, 'RGB')
    assert before == (level.time, level.player.rect, game.save['flags'])
    pygame.quit()


@pytest.mark.parametrize('level_id', ['spotify', 'word', 'excel', 'recycle'])
def test_resizing_and_returning_to_original_size_preserves_pixels(level_id):
    game = Game()
    level = open_level(game, level_id)
    level.draw_presentation(game.presentation)
    before = pygame.image.tobytes(game.presentation, 'RGB')
    smaller = pygame.Surface((960, 540))
    level.draw_presentation(smaller)
    level.draw_presentation(game.presentation)
    assert before == pygame.image.tobytes(game.presentation, 'RGB')
    pygame.quit()
