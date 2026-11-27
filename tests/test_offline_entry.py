"""Entrada de Chrome: reloj detenido, apariencia, omisión y comienzo de carrera."""
import pygame
import pytest
from general.core.game import Game
from niveles._07_chrome.escena import OfflineScene
from niveles._07_chrome.cinematicas.offline_entry_scene import OfflineEntryScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_entry_freezes_run_and_skip_returns_same_offline_level(character, reduced):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = OfflineScene(game)
    game.scenes.push(level)
    before = level.player.rect.copy(), level.run_time, level.time
    scene = OfflineEntryScene(game, level)
    game.scenes.push(scene)
    scene.update(4)
    scene.draw_presentation(game.presentation)
    assert (level.player.rect, level.run_time, level.time) == before
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert game.scenes.top is level and level.autoscroll
    assert game.save['character'] == character
    assert game.save['flags'].count(scene.ENTRY_FLAG) == 1
    assert not scene.channels
    pygame.quit()


def test_chrome_entry_once_and_continue_has_no_movie():
    from general.scenes.levels import open_level
    game = Game()
    game.save['flags'] += ['desktop_intro', 'notepad_done']
    desktop = DesktopScene(game)
    game.scenes.push(desktop)
    icon = next(icon for icon in desktop.icons if icon.key == 'chrome')
    desktop._open(icon)
    assert isinstance(game.scenes.top, OfflineEntryScene)
    game.scenes.top._finish()
    assert isinstance(game.scenes.top, OfflineScene)
    assert isinstance(open_level(game, 'offline'), OfflineScene)
    game.scenes.replace(desktop)
    desktop._open(icon)
    assert isinstance(game.scenes.top, OfflineScene)
    pygame.quit()


def test_fixed_fps_finish_and_cues_once_without_audio(monkeypatch):
    game = Game()
    game.audio.enabled = False
    level = OfflineScene(game)
    game.scenes.push(level)
    scene = OfflineEntryScene(game, level)
    game.scenes.push(scene)
    cues = []
    monkeypatch.setattr(scene, '_play', cues.append)
    for _ in range(round(scene.duration * 20)):
        scene.update(.05)
    assert scene.finished and game.scenes.top is level
    assert cues == [name for _, name in scene.ENTRY_CUES]
    assert level.run_time == 0
    pygame.quit()

def test_reduced_shot_is_stable_and_full_size_fallback_is_not_blank():
    game = Game()
    game.save['options']['reduce_effects'] = True
    level = OfflineScene(game)
    scene = OfflineEntryScene(game, level)
    assert pygame.surfarray.array3d(scene.frozen).std() > 0
    images = []
    for time in (4.4, 4.6):
        scene.time = time
        scene.draw_presentation(game.presentation)
        images.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert images[0] == images[1]
    pygame.quit()
