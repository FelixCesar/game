from general.core.resources import resource_path
import wave

import numpy as np
import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._07_chrome.escena import OfflineScene
from niveles._05_escritorio.escena import DesktopScene


def test_dinosaur_theme_is_stereo_loop_with_headroom():
    with wave.open(str(resource_path('music/offline_boss.wav', s.CARPETA_RECURSOS)), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        data = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2').reshape(-1, 2) / 32767
    assert abs(len(data) / 22050 - 32 * 60 / 144) < 1 / 22050
    assert .37 < abs(data).max() < .39
    assert .03 < np.sqrt(np.mean(data ** 2)) < .16
    assert abs(data.mean()) < .005
    assert abs(data[0] - data[-1]).max() < .02
    assert np.mean(abs(data[:, 0] - data[:, 1])) > .001


@pytest.mark.parametrize('silent', [False, True])
def test_dinosaur_theme_starts_once_and_retry_restores_runner(silent, monkeypatch):
    game = Game()
    game.save['flags'] = ['desktop_intro']
    game.audio.enabled = not silent
    game.audio.music_volume = .25
    level = OfflineScene(game)
    game.scenes.push(level)
    boss = level.bosses[0]
    lock = next(rect for rect in level.camera_locks if rect.colliderect(boss.rect))
    level.player.rect.midbottom = (lock.centerx, 224)
    level.player.pos.update(level.player.rect.topleft)
    played = []
    original = pygame.mixer.music.play
    monkeypatch.setattr(pygame.mixer.music, 'play', lambda *a, **k: (played.append(a), original(*a, **k))[1])
    level._arena()
    assert boss.active
    if silent:
        assert not played
    else:
        assert game.audio.current_music == 'offline_boss.wav'
        assert pygame.mixer.music.get_volume() == pytest.approx(.25, abs=.01)
        level._arena()
        assert len(played) == 1 and played[0] == (-1,)
    level.retry()
    if not silent:
        assert game.audio.current_music == 'offline.wav'
    game.scenes.replace(DesktopScene(game))
    if not silent:
        assert game.audio.current_music == 'desktop.wav'
    pygame.quit()
