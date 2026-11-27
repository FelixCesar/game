"""Derrota narrativa y salida automática al escritorio, sin avanzar el mundo."""

import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._02_castillo.cinematicas.guardian_defeat_scene import GuardianDefeatScene
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene, WINDOW_TIME
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.dialog_scene import DialogScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
@pytest.mark.parametrize('at', (0, 2, 5, 7, 9.5))
def test_defeat_freezes_world_and_skip_preserves_victory(character, reduced, at):
    game = Game()
    game.save['level'] = 'level2'
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = level.bosses[0]
    boss.take_hit(boss.hp)
    level._on_enemy_killed(boss)
    scene = game.scenes.top
    assert isinstance(scene, GuardianDefeatScene) and not level.bosses
    before = level.player.rect.copy(), level.player.hp, level.time
    progress = copy.deepcopy(game.save)
    scene.time = at
    game.scenes.update(.01)
    game.scenes.draw(game.surface, game.presentation)
    assert (level.player.rect, level.player.hp, level.time) == before
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    game.scenes.update(0)
    assert game.scenes.top is level and not scene.channels and not level.guardian_defeats
    progress['flags'].append(scene.FLAG)
    assert save.load() == progress == game.save
    scene._finish()
    assert game.scenes.top is level and not boss.alive
    pygame.quit()


def test_complete_defeat_then_exit_and_crash_without_pressing_buttons():
    game = Game()
    game.save['level'] = 'level2'
    game.save['options']['fourth_wall'] = False
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = level.bosses[0]
    boss.take_hit(boss.hp)
    level._on_enemy_killed(boss)
    scene = game.scenes.top
    scene.update(scene.DURATION)
    assert game.scenes.top is level and not level.bosses
    level._go('crash')
    crash = game.scenes.top
    background = crash.background
    assert isinstance(crash, CrashScene)
    for _ in range(1500):
        game.input.update([])
        game.scenes.update(1 / 60)
        if game.scenes.top is not crash:
            break
    assert game.save['level'] == 'desktop'
    assert game.save['flags'].count(GuardianDefeatScene.FLAG) == 1
    if isinstance(game.scenes.top, DialogScene):
        game.scenes.pop()  # Conserva la presentación ya existente del Cursor.
    assert isinstance(game.scenes.top, DesktopScene)
    assert game.scenes.top.background is background
    assert not crash.shaker.timer.active
    pygame.quit()


def test_error_window_stays_readable_then_breaks_automatically():
    import settings as s

    game = Game()
    game.save['options']['reduce_effects'] = True
    crash = CrashScene(game, game.presentation)
    game.scenes.push(crash)
    crash.update(s.RUPTURA_CONGELACION_TIEMPO)
    assert crash.step == 'window'
    crash.update(WINDOW_TIME - .1)
    assert crash.step == 'window'
    crash.update(.11)
    assert crash.step == 'shatter'
    pygame.quit()


def test_simultaneous_player_death_does_not_open_a_subjective_victory_scene():
    game = Game()
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    level.player.hp = 0
    boss = level.bosses[0]
    boss.take_hit(boss.hp)
    level._on_enemy_killed(boss)
    assert game.scenes.top is level and not level.bosses
    pygame.quit()
