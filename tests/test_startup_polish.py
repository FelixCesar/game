"""Entrada coherente: presentación, selección animada y música sin reinicios ni fugas."""

import wave
from array import array

import pygame

from general.core.game import Game
from general.scenes.character_scene import CharacterScene
from general.scenes.loading_scene import LoadingScene
from general.scenes.title_scene import TitleScene


def test_boot_presentation_progress_respects_both_work_and_ten_seconds(monkeypatch):
    game = Game()
    loading = LoadingScene(game, 'menu')
    captured = []
    monkeypatch.setattr(loading.art, 'draw', lambda *a, **k: captured.append(a))
    loading.completed = len(loading.jobs)
    loading.elapsed = 5
    loading._content(game.surface)
    assert captured[-1][2] == .5
    loading.completed = 0
    loading.elapsed = 9
    loading._content(game.surface)
    assert captured[-1][2] == 0
    pygame.quit()


def test_theme_continues_into_selector_and_stops_before_prologue(monkeypatch):
    from test_loading import finish_loading

    game = Game()
    played = []
    original = pygame.mixer.music.play
    monkeypatch.setattr(pygame.mixer.music, 'play',
                        lambda *a, **k: (played.append(True), original(*a, **k))[1])
    title = TitleScene(game)
    game.scenes.push(title)
    assert game.audio.current_music == 'title.wav'
    title._select('Nueva partida')
    selector = game.scenes.top
    assert isinstance(selector, CharacterScene) and len(played) == 1
    selector._start()
    finish_loading(game)
    assert game.audio.current_music != 'title.wav'
    pygame.quit()


def test_selector_showcases_actions_and_resets_on_selection():
    game = Game()
    selector = CharacterScene(game)
    game.scenes.push(selector)
    assert {'idle', 'run', 'jump', 'attack'} <= selector.previews['hombre'].keys()
    states = set()
    for time in (0, 2.4, 4.2, 5.3):
        selector.preview_time = time
        state, _, lift, _ = selector._preview_pose()
        states.add(state)
        assert lift >= 0
        selector.draw_presentation(game.presentation)
    assert states == {'idle', 'run', 'jump', 'attack'}
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)])
    selector.update(.1)
    assert selector.menu.index == 1 and selector.preview_time == 0
    game.save['options']['reduce_effects'] = True
    game.input.update([])
    selector.update(10)
    assert selector._preview_pose()[0] == 'idle'
    pygame.quit()


def test_original_startup_music_has_headroom_stereo_and_soft_loop_boundary():
    from tools.generate_startup_audio import generate
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory)
        generate(target)
        with wave.open(str(target / 'music/title.wav'), 'rb') as source:
            assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
            assert source.getnframes() / 22050 > 20
            samples = array('h', source.readframes(source.getnframes()))
            assert 0 < max(map(abs, samples)) <= round(32767 * .53)
            assert samples[::2] != samples[1::2]
            assert abs(samples[0] - samples[-2]) < 2000
        for name in ('ui_move.wav', 'ui_confirm.wav', 'ui_back.wav'):
            assert (target / 'sounds' / name).is_file()


def test_music_fade_is_nonblocking_and_does_not_restart_when_already_fading(monkeypatch):
    game = Game()
    game.audio.current_music = 'title.wav'
    fades = []
    monkeypatch.setattr(pygame.mixer.music, 'fadeout', fades.append)
    game.audio.stop_music(fade_ms=180)
    game.audio.stop_music(fade_ms=180)
    assert fades == [180] and game.audio.current_music is None
    pygame.quit()


def test_saved_volumes_apply_when_game_opens():
    from general.core import save

    game = Game()
    game.save['options']['music_volume'] = 0
    game.save['options']['sfx_volume'] = .2
    assert save.write(game.save)
    pygame.quit()
    game = Game()
    assert game.audio.music_volume == 0 and game.audio.sfx_volume == .2
    pygame.quit()


def test_options_volume_controls_persist_and_can_mute_music():
    from general.core import save
    from general.scenes.options_scene import OptionsScene, TOGGLES

    game = Game()
    scene = OptionsScene(game)
    game.scenes.push(scene)
    scene.menu.index = len(TOGGLES)
    for _ in range(10):
        game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)])
        scene.update(0)
        game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_LEFT)])
        scene.update(0)
    assert game.audio.music_volume == 0
    assert save.load()['options']['music_volume'] == 0
    assert any('Música: 0%' in label for label in scene.menu.options)
    scene.draw_presentation(game.presentation)
    pygame.quit()
