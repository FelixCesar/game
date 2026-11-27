from pathlib import Path
from general.core.resources import resource_path
import random
import struct
import wave

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.fx.transitions import Shatter
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.dialog_scene import DialogScene


def test_native_freeze_preserves_single_pixel_detail_and_copies_source():
    game = Game()
    game.save['options']['reduce_effects'] = True
    frozen = pygame.Surface((1440, 810))
    for x in range(1440):
        frozen.fill('white' if x % 2 else 'black', (x, 0, 1, 810))
    crash = CrashScene(game, frozen)
    frozen.fill('red')
    crash.draw_presentation(game.presentation)
    assert game.presentation.get_at((200, 200))[:3] == (0, 0, 0)
    assert game.presentation.get_at((201, 200))[:3] == (255, 255, 255)
    pygame.quit()


def test_shatter_covers_entire_native_source_and_moves_at_same_relative_speed():
    pygame.init()
    small = Shatter(pygame.Surface((480, 270)), random.Random(2))
    image = pygame.Surface((1441, 811))
    for x in range(image.get_width()):
        image.fill((x % 255, 73, x * 17 % 255), (x, 0, 1, image.get_height()))
    large = Shatter(image, random.Random(2))
    assert any(pygame.mask.from_surface(piece['image']).count() <
               piece['image'].get_width() * piece['image'].get_height() for piece in large.pieces)
    result = pygame.Surface(image.get_size())
    large.draw(result)
    assert pygame.image.tobytes(result, 'RGB') == pygame.image.tobytes(image, 'RGB')
    small.update(.5)
    large.update(.5)
    small.update(.5)
    large.update(.5)
    assert large.pieces[0]['vel'].y / small.pieces[0]['vel'].y == pytest.approx(811 / 270)
    pygame.quit()


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_crash_sound_events_once_reduced_has_no_flying_pieces_and_finishes(character, reduced, monkeypatch):
    game = Game()
    game.save['character'] = character
    game.save['options'].update(reduce_effects=reduced, fourth_wall=False, desktop_capture=False)
    events = []
    monkeypatch.setattr(game.audio, 'play_sfx', events.append)
    crash = CrashScene(game, game.presentation)
    game.scenes.push(crash)
    game.scenes.update(s.RUPTURA_CONGELACION_TIEMPO)
    assert crash.step == 'window' and events == ['crash.wav', 'error.wav']
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    game.scenes.update(1 / 60)
    assert crash.step == 'shatter' and events[-1] == 'shatter.wav'
    assert (crash.shatter is None) == reduced
    if reduced:
        assert not crash.camera_shake.timer.active and crash.timer.remaining <= .35
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])
    for _ in range(600):
        game.scenes.update(1 / 60)
        if not isinstance(game.scenes.top, CrashScene):
            break
    assert isinstance(game.scenes.top, (DesktopScene, DialogScene))
    assert game.save['level'] == 'desktop' and game.save['character'] == character
    assert events == ['crash.wav', 'error.wav', 'shatter.wav', 'intro_grab.wav', 'land.wav']
    pygame.quit()


def test_crash_audio_files_are_short_pcm_without_clipping():
    for name in ('crash.wav', 'error.wav', 'shatter.wav'):
        with wave.open(str(resource_path(Path('sounds') / name, s.CARPETA_RECURSOS)), 'rb') as source:
            assert source.getnchannels() == 1 and source.getsampwidth() == 2
            assert source.getframerate() == 22050
            assert .25 < source.getnframes() / source.getframerate() < .6
            data = source.readframes(source.getnframes())
        samples = struct.unpack(f'<{len(data) // 2}h', data)
        assert 0 < max(abs(sample) for sample in samples) < 32767


def test_fragments_below_the_view_are_not_rotated(monkeypatch):
    pygame.init()
    source = pygame.Surface((480, 270))
    effect = Shatter(source, random.Random(2))
    for piece in effect.pieces:
        piece['pos'].y = 10000
        piece['angle'] = 20
    monkeypatch.setattr(pygame.transform, 'rotate', lambda *args: pytest.fail('Fragmento invisible'))
    effect.draw(source)
    pygame.quit()
