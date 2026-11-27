from pathlib import Path
from general.core.resources import resource_path
import wave

import numpy as np
import pygame
import pytest

import settings as s
from general.core.audio import Audio
from general.core.assets import Assets
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._05_escritorio.escena import DesktopScene
from test_player_physics import make_map, FLAT, standing_player, step


@pytest.mark.parametrize('name,duration', [('jump.wav', .14), ('dash.wav', .18)])
def test_movement_sound_format_and_headroom(name, duration):
    with wave.open(str(resource_path(Path('sounds') / name, s.CARPETA_RECURSOS)), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        data = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2') / 32767
    assert abs(len(data) / (2 * 22050) - duration) < 1 / 22050
    assert .10 < abs(data).max() < .20
    assert abs(data[:2]).max() < .001 and abs(data[-2:]).max() < .001


def test_real_actions_emit_once_rejected_actions_are_silent_and_landing_is_single(monkeypatch):
    pygame.init()
    audio = Audio(Assets())
    sounds = []
    monkeypatch.setattr(audio, 'play_sfx', sounds.append)
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)

    def tick():
        grounded, speed = player.on_ground, player.vel.y
        step(player, inp, tilemap)
        audio.movement_feedback(player, grounded, speed)

    inp.press('jump')
    tick()
    assert sounds == ['jump.wav']
    tick()
    assert sounds == ['jump.wav']
    player.coyote.stop()
    inp.press('jump')
    tick()
    assert sounds == ['jump.wav']
    inp.press('dash')
    tick()
    assert sounds == ['jump.wav', 'dash.wav']
    inp.press('dash')
    tick()
    assert sounds == ['jump.wav', 'dash.wav']
    inp.release('jump')
    for _ in range(120):
        tick()
    assert sounds.count('land.wav') == 1
    pygame.quit()


@pytest.mark.parametrize('desktop', [False, True])
def test_scene_plays_jump_once_and_pause_does_not_repeat_it(desktop, monkeypatch):
    game = Game()
    game.save['flags'] = ['desktop_intro']
    scene = DesktopScene(game) if desktop else LevelScene(game, 'level1')
    game.scenes.push(scene)
    sounds = []
    monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
    scene.player.on_ground = True
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)])
    game.scenes.update(1 / 60)
    assert sounds.count('jump.wav') == 1
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    game.scenes.update(1 / 60)
    game.input.update([])
    game.scenes.update(1)
    assert sounds.count('jump.wav') == 1
    pygame.quit()
