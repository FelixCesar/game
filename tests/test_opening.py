import copy

import pygame
import pytest

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._00_inicio.cinematicas.opening_scene import OpeningScene, DURATION, CUES
from general.scenes.loading_scene import LoadingScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('skip', (False, True))
def test_opening_preserves_spawn_health_choice_and_progress(character, skip):
    game = Game()
    game.save['character'] = character
    level = LevelScene(game, 'level1')
    level.draw_presentation(game.presentation)
    rect = level.player.rect.copy()
    health = level.player.hp
    saved = copy.deepcopy(game.save)
    opening = OpeningScene(game, level)
    game.scenes.push(opening)
    for tick in range(round(DURATION * 60) + 1):
        keys = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)] if skip and tick == 1 else []
        game.input.update(keys)
        game.scenes.update(1 / 60)
        if game.scenes.top is level:
            break
    assert tick <= round(DURATION * 60) and game.scenes.top is level
    assert level.player.rect == rect and level.player.hp == health
    assert game.save == saved and level.pradera_art.character == character
    pygame.quit()


def test_only_new_game_gets_opening_and_continue_goes_to_level():
    game = Game()
    level = LevelScene(game, 'level1')
    loading = LoadingScene(game, 'level1')
    loading.ready = level
    game.scenes.push(loading)
    loading._activate()
    assert game.scenes.top is level
    candidate = copy.deepcopy(game.save)
    loading = LoadingScene(game, 'level1', candidate=candidate)
    loading.ready = level
    game.scenes.push(loading)
    loading._activate()
    assert isinstance(game.scenes.top, OpeningScene)
    assert game.save == candidate
    pygame.quit()


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
def test_opening_reduced_effects_stays_still_and_preserves_native_sources(character):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'level1')
    opening = OpeningScene(game, level)
    source = game.assets.image(f'art/personajes/{character}_reposo_fuente_v1.png')
    original = pygame.image.tobytes(source, 'RGBA')
    frames = []
    for _ in range(2):
        opening.update(.5)
        opening.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert frames[0] == frames[1]
    assert pygame.image.tobytes(source, 'RGBA') == original
    pygame.quit()


@pytest.mark.parametrize('time', (.5, 2.8, 5.5, 7, 9.5, 12.3, 13.5, 16))
@pytest.mark.parametrize('character,reduced', (('hombre', False), ('mujer', True)))
def test_skip_each_prologue_shot_preserves_world_and_stops_its_audio(time, character, reduced):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = LevelScene(game, 'level1')
    opening = OpeningScene(game, level)
    saved = copy.deepcopy(game.save)
    rect = level.player.rect.copy()
    game.scenes.push(opening)
    opening.update(time)
    opening.draw_presentation(game.presentation)
    assert level.player.rect == rect and level.time == 0
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    opening.update(0)
    assert game.scenes.top is level and not opening.channels
    assert game.save == saved and level.player.rect == rect
    pygame.quit()


def test_intro_cues_fire_once_and_are_stopped_when_skipping(monkeypatch):
    game = Game()
    level = LevelScene(game, 'level1')
    opening = OpeningScene(game, level)
    played, stopped = [], []
    class Channel:
        def stop(self):
            stopped.append(True)
        def set_volume(self, value):
            assert 0 <= value <= 1
    class Sound:
        def __init__(self, path):
            self.path = path
        def set_volume(self, volume):
            assert volume == game.audio.sfx_volume
        def play(self, loops=0):
            played.append((self.path, loops))
            return Channel()
    monkeypatch.setattr(game.assets, 'sound', Sound)
    game.audio.enabled = True
    game.scenes.push(opening)
    for _ in range(170):
        opening.update(.1)
    expected = ['sounds/intro_room.wav'] + [f'sounds/{name}' for _, name in CUES]
    assert [name for name, _ in played] == expected
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    opening.update(0)
    assert len(stopped) >= len(expected) and not opening.channels
    pygame.quit()


def test_action_cut_has_eight_shots_and_moves_the_person_without_moving_the_level():
    game = Game()
    level = LevelScene(game, 'level1')
    opening = OpeningScene(game, level)
    times = (.5, 2.8, 5.5, 7, 9, 12.3, 13.5, 16)
    shots = []
    for time in times:
        opening.time = time
        shots.append(opening.shot)
        opening.draw_presentation(game.presentation)
    assert shots == ['room', 'mouse', 'screen', 'reaction', 'pull', 'null', 'fall', 'wake']
    opening.time = 9
    opening.draw_presentation(game.presentation)
    before = pygame.image.tobytes(game.presentation, 'RGB')
    opening.time = 10
    opening.draw_presentation(game.presentation)
    assert before != pygame.image.tobytes(game.presentation, 'RGB')
    assert level.time == 0
    pygame.quit()


def test_falling_sprite_uses_new_choice_even_before_candidate_is_committed():
    game = Game()
    game.save['character'] = 'hombre'
    level = LevelScene(game, 'level1')
    opening = OpeningScene(game, level, character='mujer')
    frames, _ = opening.fall_frames
    assert frames[0][0].get_parent() is game.assets.image('art/personajes/mujer_aereo_fuente_v1.png')
    pygame.quit()
