import pygame
import pytest

import settings as s
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from general.scenes.death_scene import DeathScene
from general.scenes.title_scene import TitleScene


@pytest.mark.parametrize('with_title', [False, True])
def test_death_return_menu_restores_music_and_has_no_leftover_level(with_title):
    game = Game()
    if with_title:
        game.scenes.push(TitleScene(game))
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = DeathScene(game, level)
    game.scenes.push(scene)
    assert scene.window.buttons == ('Reintentar', 'Volver al menú')
    scene.window.index = 1
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    scene.update(0)
    assert isinstance(game.scenes.top, TitleScene)
    assert game.audio.current_music == 'title.wav'
    game.scenes.pop()
    assert game.scenes.empty
    pygame.quit()


@pytest.mark.parametrize('character', ['hombre', 'mujer'])
def test_retry_preserves_checkpoint_character_and_restores_music(character):
    game = Game()
    game.save['character'] = character
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    level._activate(level.checkpoints[0])
    checkpoint = level.checkpoint
    level.player.hp = 0
    scene = DeathScene(game, level)
    game.scenes.push(scene)
    assert game.audio.current_music is None
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    scene.update(0)
    assert game.scenes.top is level and level.checkpoint == checkpoint
    assert tuple(level.player.pos) == checkpoint and level.player.hp == s.VIDA_MAXIMA
    assert game.save['character'] == character and game.audio.current_music == 'level1.wav'
    pygame.quit()


def test_navigation_cues_once_and_render_keeps_world_frozen(monkeypatch):
    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = DeathScene(game, level)
    game.scenes.push(scene)
    sounds = []
    monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
    before = (level.time, level.player.rect.copy(), list(game.save['flags']))
    game.scenes.draw(game.surface, game.presentation)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)])
    scene.update(0)
    game.input.update([])
    scene.update(1)
    assert sounds == ['ui_move.wav']
    assert before == (level.time, level.player.rect, game.save['flags'])
    pygame.quit()
