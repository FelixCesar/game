import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.options_scene import OptionsScene, TOGGLES, VOLUMES


@pytest.mark.parametrize('index', range(len(TOGGLES) + len(VOLUMES)))
def test_option_persists_on_restart_without_changing_progress(index):
    game = Game()
    game.save['flags'] = ['desktop_intro', 'notepad_done']
    game.save['fragments'] = ['notepad:f1']
    game.save['options']['custom_preference'] = 'retained'
    before = copy.deepcopy(game.save)
    scene = OptionsScene(game)
    scene.menu.index = index
    key = pygame.K_RETURN if index < len(TOGGLES) else pygame.K_LEFT
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=key)])
    scene.update(0)
    stored = save.load()
    assert stored['flags'] == before['flags'] and stored['fragments'] == before['fragments']
    assert stored['options']['custom_preference'] == 'retained'
    restarted = Game()
    if index < len(TOGGLES):
        option = TOGGLES[index][1]
        assert restarted.option(option) is not before['options'][option]
    else:
        option = VOLUMES[index - len(TOGGLES)][1]
        assert getattr(restarted.audio, option) == pytest.approx(before['options'][option] - .1)
    assert scene.notice == 'Cambios guardados' and not scene.save_error
    pygame.quit()


def test_failed_save_is_visible_and_change_remains_active(monkeypatch):
    game = Game()
    scene = OptionsScene(game)
    scene.menu.index = len(TOGGLES)
    monkeypatch.setattr(save, 'write', lambda *a: False)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)])
    scene.update(0)
    assert game.audio.music_volume == pytest.approx(.6)
    assert scene.save_error and 'No se pudo guardar' in scene.notice
    before = copy.deepcopy(game.save)
    assert scene.draw_presentation(game.presentation)
    assert game.save == before
    monkeypatch.setattr(save, 'write', lambda *a: True)
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_LEFT),
                       pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)])
    scene.update(0)
    assert not scene.save_error and scene.notice == 'Cambios guardados'
    pygame.quit()
