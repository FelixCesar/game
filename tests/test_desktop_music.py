from general.core.resources import resource_path
import wave

import numpy as np
import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene, COMPLETION


def test_desktop_music_is_stereo_loop_with_headroom():
    with wave.open(str(resource_path('music/desktop.wav', s.CARPETA_RECURSOS)), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        samples = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2').reshape(-1, 2) / 32767
    assert len(samples) == 24 * 22050
    assert .27 < abs(samples).max() < .29
    assert .02 < np.sqrt(np.mean(samples ** 2)) < .12
    assert abs(samples.mean()) < .005
    assert abs(samples[0] - samples[-1]).max() < .02
    assert np.mean(abs(samples[:, 0] - samples[:, 1])) > .001


@pytest.mark.parametrize('app', ['notepad', 'chrome', 'word', 'excel', 'recycle_bin', 'spotify'])
def test_hub_theme_changes_for_apps_and_returns_without_restarting_same_track(app, monkeypatch):
    game = Game()
    game.save['flags'] = ['desktop_intro', *COMPLETION.values(), 'notepad_entry', 'offline_entry',
                          'word_entry', 'excel_entry', 'recycle_entry', 'spotify_entry']
    game.audio.music_volume = .25
    played = []
    original = pygame.mixer.music.play
    monkeypatch.setattr(pygame.mixer.music, 'play', lambda *a, **k: (played.append(a), original(*a, **k))[1])
    hub = DesktopScene(game)
    game.scenes.push(hub)
    assert game.audio.current_music == 'desktop.wav'
    assert pygame.mixer.music.get_volume() == pytest.approx(.25, abs=.01)
    hub.on_enter()
    assert len(played) == 1 and played[0] == (-1,)
    hub._open(next(icon for icon in hub.icons if icon.key == app))
    assert game.audio.current_music != 'desktop.wav'
    game.scenes.replace(hub)
    assert game.audio.current_music == 'desktop.wav'
    pygame.quit()
