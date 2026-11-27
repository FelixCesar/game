import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from niveles._05_escritorio.escena import DesktopScene, SPAWN
from general.scenes.dialog_scene import DialogScene
from general.scenes.title_scene import TitleScene
from niveles._07_chrome.escena import OfflineScene
from niveles._07_chrome.cinematicas.offline_ending_scene import OfflineEndingScene
from general.scenes.credits_scene import CreditsScene


def advance(game, crash, target):
    for _ in range(700):
        if crash.step == target:
            return
        events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)] if crash.step == 'window' else []
        game.input.update(events)
        game.scenes.update(1 / 60)
    raise AssertionError(f'No llegó a {target}')


@pytest.mark.parametrize('step', ('freeze', 'window', 'shatter', 'fall', 'land', 'hello'))
@pytest.mark.parametrize('character,reduced', (('hombre', False), ('mujer', True)))
def test_skip_from_each_crash_stage_has_same_destination_flags_and_spawn(step, character, reduced):
    outcomes = []
    for skip in (False, True):
        game = Game()
        game.save = copy.deepcopy(save.DEFAULTS)
        game.save['character'] = character
        game.save['options'].update(reduce_effects=reduced, fourth_wall=False, desktop_capture=False)
        game.scenes.push(TitleScene(game))
        crash = CrashScene(game, pygame.Surface((480, 270)))
        game.scenes.push(crash)
        advance(game, crash, step)
        if not skip:
            advance(game, crash, 'hello')
        key = pygame.K_ESCAPE if skip else pygame.K_RETURN
        game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN),
                           pygame.event.Event(pygame.KEYDOWN, key=key)])
        game.scenes.update(1 / 60)
        assert isinstance(game.scenes.top, DialogScene)
        game.scenes.pop()
        desktop = game.scenes.top
        assert isinstance(desktop, DesktopScene)
        assert tuple(desktop.player.spawn) == SPAWN
        assert not crash.shaker.timer.active and not crash.camera_shake.timer.active
        snapshot = copy.deepcopy(game.save)
        outcomes.append((snapshot, desktop.player.rect.copy()))
        crash._finish()
        assert game.save == snapshot and game.scenes.top is desktop
        pygame.quit()
    assert outcomes[0] == outcomes[1]


def test_window_shake_stop_restores_original_position(monkeypatch):
    from general.meta.fourth_wall import WindowShaker
    positions = []
    monkeypatch.setattr(pygame.display, 'get_window_position', lambda: (100, 200))
    monkeypatch.setattr(pygame.display, 'set_window_position', positions.append)
    shaker = WindowShaker()
    shaker.start(8, 1)
    shaker.update(.1)
    shaker.stop()
    assert positions[-1] == (100, 200) and not shaker.timer.active


@pytest.mark.parametrize('skip', (False, True))
def test_completed_offline_ending_can_skip_but_not_reopen_combat(skip):
    game = Game()
    game.scenes.push(TitleScene(game))
    level = OfflineScene(game)
    game.scenes.push(level)
    boss = level.bosses[0]
    level._on_enemy_killed(boss)
    rect = level.player.rect.copy()
    health = level.player.hp
    if skip:
        game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    for _ in range(round(OfflineEndingScene.EXIT_DURATION*60)+2):
        game.scenes.update(1 / 60)
        if any(isinstance(scene, DesktopScene) for scene in game.scenes._stack):
            break
    desktop = next((scene for scene in game.scenes._stack if isinstance(scene, DesktopScene)), None)
    assert desktop is not None
    assert not desktop._locked(next(icon for icon in desktop.icons if icon.key == 'word'))
    assert game.save['flags'].count('offline_done') == 1
    assert level.player.rect == rect and level.player.hp == health
    pygame.quit()


def test_continue_after_crash_does_not_repeat_crash_or_desktop_intro():
    from test_loading import finish_loading
    game = Game()
    game.save['level'] = 'desktop'
    game.save['started'] = True
    game.save['flags'] = ['desktop_intro']
    assert save.write(game.save)
    game = Game()
    title = TitleScene(game)
    game.scenes.push(title)
    title._select('Continuar')
    finish_loading(game)
    assert isinstance(game.scenes.top, DesktopScene)
    assert game.scenes.top.sweep < 0
    pygame.quit()
