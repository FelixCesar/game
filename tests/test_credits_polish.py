import copy

import pygame
import pytest

from general.core.game import Game
from general.scenes.title_scene import TitleScene
from general.scenes.credits_scene import CreditsScene


@pytest.mark.parametrize('progress', [False, True])
def test_menu_opens_credits_and_returns_without_changing_progress(progress):
    game = Game()
    game.save['started'] = progress
    title = TitleScene(game)
    game.scenes.push(title)
    assert 'Créditos' in title.menu.options
    title.menu.index = title.menu.options.index('Créditos')
    assert title.draw_presentation(game.presentation)
    before = copy.deepcopy(game.save)
    title._select('Créditos')
    assert isinstance(game.scenes.top, CreditsScene)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    game.scenes.update(0)
    assert game.scenes.top is title and game.save == before
    assert game.audio.current_music == 'title.wav'
    pygame.quit()


def test_reduced_effects_keeps_credits_still_until_manual_scroll():
    game = Game()
    game.save['options']['reduce_effects'] = True
    scene = CreditsScene(game)
    game.scenes.push(scene)
    initial = scene.y
    scene.update(5)
    assert scene.y == initial
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)])
    scene.update(0)
    assert scene.y < initial
    pygame.quit()


def test_credit_draw_preserves_clip_progress_and_scroll_position():
    game = Game()
    scene = CreditsScene(game)
    surface = game.surface
    surface.set_clip(pygame.Rect(10, 10, 450, 240))
    before = (surface.get_clip(), scene.y, copy.deepcopy(game.save))
    scene.draw(surface)
    scene.draw(surface)
    assert before == (surface.get_clip(), scene.y, game.save)
    pygame.quit()
