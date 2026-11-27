from pathlib import Path
from general.core.resources import resource_path
import wave

import numpy as np
import pygame
import pytest

import settings as s
from general.core.game import Game
from general.scenes.level_scene import LevelScene


@pytest.mark.parametrize('level_id', ['level1', 'level2'])
def test_act1_has_original_stereo_loop_with_headroom(level_id):
    assert s.NIVELES[level_id]['music'] == f'{level_id}.wav'
    with wave.open(str(resource_path(Path('music') / f'{level_id}.wav', s.CARPETA_RECURSOS)), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        assert abs(source.getnframes() / 22050 - 32 * 60 / 96) < 1 / 22050
        samples = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2').reshape(-1, 2) / 32767
    assert .30 < np.max(np.abs(samples)) < .40
    assert .025 < np.sqrt(np.mean(samples ** 2)) < .16
    assert abs(samples.mean()) < .005
    assert np.max(np.abs(samples[0] - samples[-1])) < .02
    assert np.mean(np.abs(samples[:, 0] - samples[:, 1])) > .001


def test_level_themes_switch_and_ordinary_reload_does_not_restart_music(monkeypatch):
    game = Game()
    game.save['flags'] = ['villager_intro', 'castle_entry', 'guardian_intro']
    game.audio.music_volume = .25
    played = []
    original = pygame.mixer.music.play
    monkeypatch.setattr(pygame.mixer.music, 'play', lambda *a, **k: (played.append(a), original(*a, **k))[1])
    meadow = LevelScene(game, 'level1')
    game.scenes.push(meadow)
    assert game.audio.current_music == 'level1.wav'
    assert pygame.mixer.music.get_volume() == pytest.approx(.25, abs=.01)
    meadow._play_level_music()
    assert len(played) == 1 and played[0] == (-1,)
    castle = LevelScene(game, 'level2')
    game.scenes.replace(castle)
    assert game.audio.current_music == 'level2.wav' and len(played) == 2
    game.audio.enabled = False
    castle._play_level_music()
    assert len(played) == 2
    pygame.quit()
