from general.core.resources import resource_path
import wave

import numpy as np
import pygame
import pytest

import settings as s
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from test_notepad_boss import strike


def test_supressor_theme_has_headroom_and_continuous_stereo_loop():
    with wave.open(str(resource_path('music/notepad_boss.wav', s.CARPETA_RECURSOS)), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        data = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2').reshape(-1, 2) / 32767
    assert abs(len(data) / 22050 - 32 * 60 / 108) < 1 / 22050
    assert .33 < abs(data).max() < .35
    assert .025 < np.sqrt(np.mean(data ** 2)) < .15
    assert abs(data.mean()) < .005
    assert abs(data[0] - data[-1]).max() < .02
    assert np.mean(abs(data[:, 0] - data[:, 1])) > .001


@pytest.mark.parametrize('silent', [False, True])
def test_supressor_music_waits_for_final_letter_then_stops_on_defeat_or_retry(silent, monkeypatch):
    game = Game()
    game.audio.enabled = not silent
    game.audio.music_volume = .25
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    if not silent:
        assert game.audio.current_music == 'notepad.wav'
    for key in level.letter_keys[:-1]:
        strike(level, key)
    if not silent:
        assert game.audio.current_music == 'notepad.wav'
    played = []
    original = pygame.mixer.music.play
    monkeypatch.setattr(pygame.mixer.music, 'play', lambda *a, **k: (played.append(a), original(*a, **k))[1])
    for _ in range(2):
        strike(level, level.letter_keys[-1])
    boss = level.bosses[0]
    assert boss.armed and not level.word_done
    if not silent:
        assert game.audio.current_music == 'notepad_boss.wav'
        assert played == [(-1,)]
        assert pygame.mixer.music.get_volume() == pytest.approx(.25, abs=.01)
    else:
        assert not played
    boss.hp = 0
    boss.alive = False
    level._on_enemy_killed(boss)
    if not silent:
        assert game.audio.current_music == 'notepad.wav'
    level.retry()
    assert not level.bosses[0].armed
    if not silent:
        assert game.audio.current_music == 'notepad.wav'
    pygame.quit()
