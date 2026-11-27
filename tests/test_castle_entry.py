"""Llegada al castillo: narración única, omisión y mundo intacto."""

import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.level_scene import LevelScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
@pytest.mark.parametrize('time', (0, 4.2, 6.8, 8.8, 13.4))
def test_castle_entry_skips_each_shot_without_advancing_world(character, reduced, time):
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    previous = LevelScene(game, 'level1')
    game.scenes.push(previous)
    previous._go('level2')
    scene = game.scenes.top
    assert isinstance(scene, CastleEntryScene)
    level = scene.level
    before = (level.player.rect.copy(), level.player.hp, level.time,
              [enemy.rect.copy() for enemy in level.enemies])
    progress = copy.deepcopy(game.save)
    scene.time = time
    game.input.update([])
    game.scenes.update(.01)
    game.scenes.draw(game.surface, game.presentation)
    assert before == (level.player.rect, level.player.hp, level.time,
                      [enemy.rect for enemy in level.enemies])
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    game.scenes.update(0)
    assert game.scenes.top is level and not scene.channels
    progress['flags'].append(CastleEntryScene.FLAG)
    assert game.save == progress and save.load() == progress
    assert 'clip' not in game.save['glitches']
    pygame.quit()


def test_castle_entry_completion_continue_retry_and_revisit_do_not_repeat():
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene
    from general.scenes.loading_scene import LoadingScene
    from test_loading import finish_loading

    game = Game()
    previous = LevelScene(game, 'level1')
    game.scenes.push(previous)
    previous._go('level2')
    scene = game.scenes.top
    game.audio.enabled = False
    game.scenes.update(CastleEntryScene.DURATION)
    assert game.scenes.top is scene.level
    scene.level.retry()
    assert game.scenes.top is scene.level
    game.scenes.replace(LoadingScene(game, 'level2'))
    finish_loading(game)
    assert type(game.scenes.top) is LevelScene
    previous = LevelScene(game, 'level1')
    game.scenes.replace(previous)
    previous._go('level2')
    assert type(game.scenes.top) is LevelScene
    assert game.save['flags'].count(CastleEntryScene.FLAG) == 1
    pygame.quit()


def test_gate_stays_inside_arch_and_sources_are_not_modified():
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    level = LevelScene(game, 'level2')
    scene = CastleEntryScene(game, level)
    source = pygame.image.tobytes(scene.sources[1], 'RGBA')
    surface = pygame.Surface((1440, 810), pygame.SRCALPHA)
    bounds = pygame.Rect(*(value * 3 for value in scene.ARCH))
    for time in (0, .8, 1.3, 1.8, 2.3, 2.8):
        scene.time = time
        surface.fill((0, 0, 0, 0))
        scene._draw_gate(surface)
        mask = pygame.mask.from_surface(surface)
        if scene._gate_progress() == 1:
            assert mask.count() == 0
        else:
            assert mask.count() > 0 and bounds.contains(surface.get_bounding_rect())
    assert source == pygame.image.tobytes(scene.sources[1], 'RGBA')
    pygame.quit()


def test_reduced_corridor_is_static_and_no_audio_device_is_required():
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    game.audio.enabled = False
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'level2')
    scene = CastleEntryScene(game, level)
    game.scenes.push(scene)
    images = []
    for time in (4.2, 4.8):
        scene.time = time
        scene.draw_presentation(game.presentation)
        images.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert images[0] == images[1] and not scene.channels
    game.scenes.update(scene.DURATION)
    assert game.scenes.top is level
    pygame.quit()


def test_cues_crossed_once_and_start_skip_cleans_audio(monkeypatch):
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    played, stopped = [], []

    class Channel:
        def set_volume(self, volume):
            self.volume = volume

        def stop(self):
            stopped.append(True)

    class Sound:
        def __init__(self, path):
            self.path = path

        def set_volume(self, volume):
            assert volume == game.audio.sfx_volume

        def play(self, loops=0):
            played.append((self.path, loops))
            return Channel()

    monkeypatch.setattr(game.assets, 'sound', Sound)
    level = LevelScene(game, 'level2')
    scene = CastleEntryScene(game, level)
    game.scenes.push(scene)
    scene.update(scene.ERROR_AT + .6)
    scene.update(.1)
    assert played == [('sounds/castle_ambience.wav', -1)] + [
        (f'sounds/{name}', 0) for _, name in scene.CUES]
    assert scene.ambience.volume == pytest.approx(.15)
    scene.update(3)
    assert scene.ambience.volume == 1
    ambience = scene.ambience
    ambience.set_volume(.15)
    game.input.update([pygame.event.Event(pygame.JOYBUTTONDOWN, button=7, instance_id=0)])
    scene.update(0)
    assert game.scenes.top is level and not scene.channels
    assert len(stopped) == len(played)
    assert ambience.volume == 1
    pygame.quit()


@pytest.mark.parametrize('skip', (False, True))
def test_finish_restores_the_existing_level_music_once(skip, monkeypatch):
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    level = LevelScene(game, 'level2')
    calls = []
    monkeypatch.setattr(level, '_play_level_music', lambda: calls.append(True))
    scene = CastleEntryScene(game, level)
    game.scenes.push(scene)
    if skip:
        game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    scene.update(0 if skip else scene.DURATION)
    assert calls == [True] and game.scenes.top is level
    pygame.quit()


def test_hands_show_in_subjective_shots_and_leave_when_side_view_returns(monkeypatch):
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    scene = CastleEntryScene(game, LevelScene(game, 'level2'))
    calls = []
    original = scene.hands.draw
    monkeypatch.setattr(scene.hands, 'draw', lambda *a, **k: (calls.append(True), original(*a, **k))[1])
    for time, visible in ((.4, True), (1.8, True), (4.2, True), (8.7, True), (13.4, False)):
        calls.clear()
        scene.time = time
        scene.draw_presentation(game.presentation)
        assert bool(calls) == visible
    pygame.quit()


@pytest.mark.parametrize('size', ((480, 270), (1440, 810)))
def test_castle_hands_remain_attached_and_keep_doorway_clear(size):
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    scene = CastleEntryScene(game, LevelScene(game, 'level2'))
    surface = pygame.Surface(size, pygame.SRCALPHA)
    doorway = pygame.Rect(size[0] * .4, size[1] * .3, size[0] * .2, size[1] * .5)
    for time in (.4, 1.8, 3.5, 6.5, 8, 8.7, 10.8, 12.5):
        scene.time = time
        surface.fill((0, 0, 0, 0))
        scene._draw_hands(surface)
        bodies = pygame.mask.from_surface(surface).connected_components(30)
        assert len(bodies) == 2
        assert all(body.get_bounding_rects()[0].top >= round(size[1] * .38)
                   for body in bodies), 'Las manos deben quedar bajas, sin antebrazos exagerados'
        assert all(body.get_bounding_rects()[0].bottom == round(size[1] * 246 / 270)
                   for body in bodies)
        assert not pygame.mask.from_surface(surface.subsurface(doorway)).count()
    pygame.quit()


def test_anomaly_has_anticipation_recoil_guard_and_recovery():
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    scene = CastleEntryScene(game, LevelScene(game, 'level2'))
    scene.time = 7.2
    assert scene._reaction() == (0, 0)
    scene.time = 8.7
    recoil, guard = scene._reaction()
    assert recoil > .5 and guard > .5
    scene.time = 10.6
    recoil, guard = scene._reaction()
    assert recoil == 0 and guard > .8
    scene.time = 12.2
    assert scene._reaction() == (0, 0)
    assert len(scene.SOURCES) == 4
    pygame.quit()


def test_detail_glitch_recovers_and_does_not_modify_its_source():
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    scene = CastleEntryScene(game, LevelScene(game, 'level2'))
    source = pygame.image.tobytes(scene.sources[3], 'RGBA')
    images = []
    for time in (7, 8.7, 10.1):
        scene.time = time
        scene._draw_detail(game.presentation)
        images.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert images[0] != images[1] and images[0] == images[2]
    assert source == pygame.image.tobytes(scene.sources[3], 'RGBA')
    game.save['options']['reduce_effects'] = True
    scene.time = 8.6
    scene.draw_presentation(game.presentation)
    stable = pygame.image.tobytes(game.presentation, 'RGB')
    scene.time = 8.9
    scene.draw_presentation(game.presentation)
    assert stable == pygame.image.tobytes(game.presentation, 'RGB')
    pygame.quit()


def test_fault_is_noticed_then_inspected_before_repeating_near_the_hand():
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene

    game = Game()
    scene = CastleEntryScene(game, LevelScene(game, 'level2'))
    assert scene.DETAIL_END - scene.DETAIL_AT >= 4
    assert scene.ERROR_END - scene.ERROR_AT >= 1
    assert scene.NOTICE_AT < scene.DETAIL_AT < scene.REACH_AT < scene.ERROR_AT
    scene.time = scene.REACH_AT + .5
    assert scene._reach() > .5 and scene._reaction() == (0, 0)
    scene.time = scene.ERROR_AT + .5
    assert scene._reaction()[0] > .5
    pygame.quit()
