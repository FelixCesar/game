import pygame
import pytest

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from general.scenes.pause_scene import PauseScene
from general.scenes.title_scene import TitleScene


@pytest.mark.parametrize('with_title', [False, True])
def test_exit_pause_recreates_menu_and_restores_its_music(with_title):
    game = Game()
    if with_title:
        game.scenes.push(TitleScene(game))
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    pause = PauseScene(game, level)
    game.scenes.push(pause)
    pause.menu.index = 3
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    pause.update(0)
    assert isinstance(game.scenes.top, TitleScene)
    assert game.audio.current_music == 'title.wav'
    game.scenes.pop()
    assert game.scenes.empty
    pygame.quit()


def test_pause_draw_does_not_advance_world_and_navigation_sounds_once(monkeypatch):
    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    pause = PauseScene(game, level)
    game.scenes.push(pause)
    sounds = []
    monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
    before = (level.time, level.player.rect.copy(), list(game.save['flags']))
    for _ in range(2):
        game.scenes.draw(game.surface, game.presentation)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)])
    pause.update(0)
    game.input.update([])
    pause.update(1)
    assert sounds == ['ui_move.wav']
    assert before == (level.time, level.player.rect, game.save['flags'])
    pygame.quit()


@pytest.mark.parametrize('choice', [0, 1, 2])
def test_continue_restart_and_options_keep_the_expected_level(choice):
    from general.scenes.options_scene import OptionsScene

    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    level.time = 12
    level.player.hp = 1
    pause = PauseScene(game, level)
    game.scenes.push(pause)
    pause.menu.index = choice
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    pause.update(0)
    if choice == 2:
        assert isinstance(game.scenes.top, OptionsScene)
        game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
        game.scenes.update(0)
        assert game.scenes.top is pause and level.time == 12 and level.player.hp == 1
    else:
        assert game.scenes.top is level
        assert (level.time, level.player.hp) == ((0, 5) if choice == 1 else (12, 1))
    pygame.quit()
