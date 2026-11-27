from pathlib import Path
from general.core.resources import resource_path
import wave

import numpy as np
import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._08_word.escena import WordScene
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.cinematicas.excel_boss_intro_scene import ExcelBossIntroScene


@pytest.mark.parametrize('name,bpm', [('word_boss.wav', 120), ('excel_boss.wav', 104)])
def test_editor_boss_loop_has_headroom_and_stereo(name, bpm):
    with wave.open(str(resource_path(Path('music') / name, s.CARPETA_RECURSOS)), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        data = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2').reshape(-1, 2) / 32767
    assert abs(len(data) / 22050 - 32 * 60 / bpm) < 1 / 22050
    assert .35 < abs(data).max() < .37
    assert .025 < np.sqrt(np.mean(data ** 2)) < .15
    assert abs(data.mean()) < .005
    assert abs(data[0] - data[-1]).max() < .02
    assert np.mean(abs(data[:, 0] - data[:, 1])) > .001


@pytest.mark.parametrize('kind,seen', [('word', True), ('excel', False), ('excel', True)])
def test_boss_music_after_intro_or_revisit_and_retry_restores_level(kind, seen, monkeypatch):
    game = Game()
    game.save['flags'] = ['excel_ref_intro'] if seen else []
    game.audio.music_volume = .25
    level = (WordScene if kind == 'word' else ExcelScene)(game)
    game.scenes.push(level)
    boss = level.bosses[0]
    level.player.rect.midbottom = (boss.rect.centerx, boss.rect.bottom)
    level.player.pos.update(level.player.rect.topleft)
    played = []
    original = pygame.mixer.music.play
    monkeypatch.setattr(pygame.mixer.music, 'play', lambda *a, **k: (played.append(a), original(*a, **k))[1])
    level._arena()
    if kind == 'excel' and not seen:
        assert isinstance(game.scenes.top, ExcelBossIntroScene) and not boss.active
        assert game.audio.current_music is None
        game.scenes.top._finish()
    assert boss.active and game.audio.current_music == f'{kind}_boss.wav'
    assert pygame.mixer.music.get_volume() == pytest.approx(.25, abs=.01)
    level._arena()
    assert played == [(-1,)]
    level.retry()
    assert game.audio.current_music == 'notepad.wav'
    pygame.quit()
