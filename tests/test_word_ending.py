"""Cierre de Word: derrota, salida subjetiva y continuidad del escritorio."""
import pygame
import pytest
from general.core.game import Game
from general.core import save
from niveles._08_word.escena import WordScene
from niveles._08_word.cinematicas.word_ending_scene import WordEndingScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
@pytest.mark.parametrize('exiting', (False, True))
def test_ending_freezes_world_and_skip_keeps_progress(character, reduced, exiting):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    game.save['flags'] += ['desktop_intro', 'word_done']
    level = WordScene(game)
    game.scenes.push(level)
    scene = WordEndingScene(game, level, exiting=exiting)
    game.scenes.push(scene)
    before = level.player.rect.copy(), level.player.hp, level.time, [page.time for page in level.pages]
    for time in ((.1, 2, 4, 6.5) if exiting else (.1, 1.2, 3, 5, 8, 10.5)):
        scene.time = time
        assert scene.draw_presentation(game.presentation)
    assert before == (level.player.rect, level.player.hp, level.time, [page.time for page in level.pages])
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert isinstance(game.scenes.top, DesktopScene) if exiting else game.scenes.top is level
    assert game.save['flags'].count(scene.flag) == 1
    assert save.load()['character'] == character and 'word_done' in save.load()['flags']
    assert not scene.channels
    if exiting:
        assert save.load()['level'] == 'desktop'
        assert game.scenes.top is scene.desktop
    pygame.quit()


def test_last_typo_starts_defeat_once_and_exit_returns_desktop():
    game = Game()
    game.save['flags'].append('desktop_intro')
    level = WordScene(game)
    game.scenes.push(level)
    boss = level.bosses[0]
    boss.hp = 0
    boss.alive = False
    level._on_enemy_killed(boss)
    assert isinstance(game.scenes.top, WordEndingScene)
    assert not game.scenes.top.exiting
    game.scenes.top._finish()
    assert game.scenes.top is level and not level.bosses
    level._go('desktop')
    assert isinstance(game.scenes.top, WordEndingScene) and game.scenes.top.exiting
    game.scenes.top._finish()
    assert isinstance(game.scenes.top, DesktopScene)
    assert game.save['level'] == 'desktop'
    level = WordScene(game)
    game.scenes.replace(level)
    boss = level.bosses[0]
    boss.hp = 0
    boss.alive = False
    level._on_enemy_killed(boss)
    assert game.scenes.top is level
    level._go('desktop')
    assert isinstance(game.scenes.top, DesktopScene)
    pygame.quit()


@pytest.mark.parametrize('exiting', (False, True))
def test_complete_with_large_dt_plays_cues_once_and_releases_channels(exiting, monkeypatch):
    game = Game()
    game.audio.enabled = False
    game.save['flags'].append('desktop_intro')
    level = WordScene(game)
    game.scenes.push(level)
    scene = WordEndingScene(game, level, exiting=exiting)
    game.scenes.push(scene)
    cues = []
    monkeypatch.setattr(scene, '_play', cues.append)
    scene.update(scene.duration)
    scene.update(1)
    assert cues == [name for _, name in scene.cues]
    assert scene.finished and not scene.channels and level.time == 0
    pygame.quit()
