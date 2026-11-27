"""Entrada y archivo guardado: mundo detenido, omisión y continuidad."""
import pygame
import pytest
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize('saved', (False, True))
@pytest.mark.parametrize('reduced', (False, True))
def test_skip_preserves_character_world_and_completes_once(saved, reduced):
    game = Game()
    game.save['character'] = 'mujer'
    game.save['options']['reduce_effects'] = reduced
    game.save['flags'].append('desktop_intro')
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    before = level.player.rect.copy(), level.time, level.next_letter
    if saved:
        level.word_done = True
        game.save['flags'].append('notepad_done')
    scene = NotepadCinematicScene(game, level, saved=saved)
    game.scenes.push(scene)
    scene.update(.7)
    scene.draw_presentation(game.presentation)
    assert before == (level.player.rect, level.time, level.next_letter)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    scene.update(.01)
    scene._finish()
    assert game.save['flags'].count(scene.flag) == 1
    assert game.save['character'] == 'mujer'
    assert game.scenes.top is level
    assert not scene.channels
    pygame.quit()


def test_entry_only_from_desktop_not_continue_and_not_repeated():
    game = Game()
    game.save['flags'].append('desktop_intro')
    desktop = DesktopScene(game)
    game.scenes.push(desktop)
    icon = next(icon for icon in desktop.icons if icon.key == 'notepad')
    desktop._open(icon)
    assert isinstance(game.scenes.top, NotepadCinematicScene)
    game.scenes.top._finish()
    level = game.scenes.top
    from general.scenes.levels import open_level
    assert isinstance(open_level(game, 'notepad'), LevelScene)
    game.scenes.replace(desktop)
    desktop._open(icon)
    assert isinstance(game.scenes.top, LevelScene)
    pygame.quit()


@pytest.mark.parametrize('saved', (False, True))
def test_timeline_cues_crossed_once_without_audio_and_natural_finish(saved, monkeypatch):
    game = Game()
    game.audio.enabled = False
    game.save['flags'].append('desktop_intro')
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    scene = NotepadCinematicScene(game, level, saved=saved)
    game.scenes.push(scene)
    calls = []
    monkeypatch.setattr(scene, '_play', calls.append)
    scene.update(5)
    expected = [name for at, name in scene.cues if at <= 5]
    assert calls == expected
    scene.update(0)
    assert calls == expected
    scene.update(scene.duration)
    assert scene.finished
    assert not isinstance(game.scenes.top, NotepadCinematicScene)
    pygame.quit()


def test_exit_closes_only_when_player_chooses_to_leave():
    game = Game()
    game.save['flags'].append('desktop_intro')
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    level.word_done = True
    scene = NotepadCinematicScene(game, level, saved=True)
    game.scenes.push(scene)
    scene.update(scene.duration)
    assert game.scenes.top is level
    level._go('desktop')
    closing = game.scenes.top
    assert isinstance(closing, NotepadCinematicScene) and closing.exiting
    closing.draw_presentation(game.presentation)
    closing.update(closing.duration)
    assert isinstance(game.scenes.top, DesktopScene)
    assert game.save['level'] == 'desktop'
    pygame.quit()


@pytest.mark.parametrize('saved', (False, True))
def test_reduced_static_shots_and_sources_remain_unchanged(saved):
    game = Game()
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'notepad')
    scene = NotepadCinematicScene(game, level, saved=saved)
    source = pygame.image.tobytes(scene.background, 'RGB')
    snapshots = []
    for time in ((4, 4.2) if saved else (4.4, 4.6)):
        scene.time = time
        scene.draw_presentation(game.presentation)
        snapshots.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert snapshots[0] == snapshots[1]
    assert pygame.image.tobytes(scene.background, 'RGB') == source
    pygame.quit()


def test_exit_skip_stops_owned_audio_and_does_not_repeat():
    game = Game()
    game.save['flags'].append('desktop_intro')
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    scene = NotepadCinematicScene(game, level, exiting=True)
    game.scenes.push(scene)
    scene.update(.25)
    channels = list(scene.channels)
    scene._finish()
    assert not scene.channels and all(not channel.get_busy() for channel in channels)
    assert scene.EXIT_FLAG in game.save['flags']
    assert isinstance(game.scenes.top, DesktopScene)
    pygame.quit()

@pytest.mark.parametrize('kwargs', ({}, {'saved': True}, {'exiting': True}))
def test_fixed_fps_export_finishes_on_exact_last_frame(kwargs):
    game = Game()
    game.save['flags'].append('desktop_intro')
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    scene = NotepadCinematicScene(game, level, **kwargs)
    game.scenes.push(scene)
    for _ in range(round(scene.duration * 20)):
        scene.update(1/20)
    assert scene.finished and scene.flag in game.save['flags']
    assert len(game.scenes._stack) == 1
    pygame.quit()

@pytest.mark.parametrize('time', (.1, .9, 1.79))
def test_opening_pages_reveal_cinematic_background_not_gameplay(time):
    game = Game()
    level = LevelScene(game, 'notepad')
    scene = NotepadCinematicScene(game, level)
    scene.frozen.fill((251, 13, 191))
    scene.background = scene.background.copy()
    scene.background.fill((31, 73, 119))
    scene.time = time
    scene.draw_presentation(game.presentation)
    assert game.presentation.get_at((game.presentation.get_width()//2, game.presentation.get_height()//2))[:3] == (31, 73, 119)
    pygame.quit()
