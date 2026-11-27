"""Primer encuentro: se omite, congela el mundo y no vuelve a reproducirse."""

import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.dialog_scene import DialogScene
from general.scenes.level_scene import LevelScene


def interact(game, level):
    npc = level.talkers[0]
    level.player.rect.midbottom = (npc.rect.left - 7, npc.rect.bottom)
    level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground = True
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)])
    game.scenes.update(1 / 60)
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_UP)])
    return game.scenes.top


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_first_encounter_freezes_world_and_skip_persists_without_repeating(character, reduced):
    from niveles._01_pradera.cinematicas.villager_scene import VillagerScene

    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    assert isinstance(scene, VillagerScene)
    player = level.player
    before = (player.rect.copy(), player.hp, level.time, [e.rect.copy() for e in level.enemies])
    progress = copy.deepcopy(game.save)
    game.scenes.update(2)
    game.scenes.draw(game.surface, game.presentation)
    assert before == (player.rect, player.hp, level.time, [e.rect for e in level.enemies])
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    game.scenes.update(0)
    assert game.scenes.top is level
    assert VillagerScene.FLAG in save.load()['flags']
    progress['flags'].append(VillagerScene.FLAG)
    assert game.save == progress
    game.save = save.load()
    level.retry()
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_ESCAPE)])
    assert type(interact(game, level)) is DialogScene
    pygame.quit()


@pytest.mark.parametrize('stage', (-1, 0, 1, 2, 3, 4, 5))
def test_every_shot_can_be_skipped_with_start_and_returns_to_side_view(stage, monkeypatch):
    from niveles._01_pradera.cinematicas.villager_scene import VillagerScene

    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    scene.time = 0 if stage == -1 else 2
    scene.index = max(0, min(4, stage))
    scene.outro = 0 if stage == 5 else None
    calls = []
    original = scene.art.draw
    monkeypatch.setattr(scene.art, 'draw', lambda *a, **k: (calls.append(True), original(*a, **k))[1])
    game.scenes.draw(game.surface, game.presentation)
    assert bool(calls) == (stage == 5), 'Solo la salida muestra al héroe desde fuera'
    game.input.update([pygame.event.Event(pygame.JOYBUTTONDOWN, button=7, instance_id=0)])
    game.scenes.update(.01)
    assert game.scenes.top is level
    assert game.save['flags'].count(VillagerScene.FLAG) == 1
    pygame.quit()


def test_first_person_art_has_transparent_center_and_reduced_effects_are_static():
    from niveles._01_pradera.cinematicas.villager_scene import VillagerScene

    game = Game()
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    overlay = game.assets.image(VillagerScene.HANDS_SOURCE)
    assert overlay.get_width() >= 1000
    center = pygame.Rect(overlay.get_width() * .4, 0,
                         overlay.get_width() * .2, overlay.get_height() * .45)
    assert pygame.mask.from_surface(overlay.subsurface(center)).count() == 0
    scene.time = 2
    scene.shown = len(scene.lines[0])
    scene.draw_presentation(game.presentation)
    before = pygame.image.tobytes(game.presentation, 'RGB')
    scene.time = 2.4
    scene.draw_presentation(game.presentation)
    assert before == pygame.image.tobytes(game.presentation, 'RGB')
    pygame.quit()


@pytest.mark.parametrize('size', ((480, 270), (1440, 810)))
def test_arms_stay_attached_and_leave_face_clear_through_every_gesture(size):
    from niveles._01_pradera.cinematicas.villager_scene import PANEL_TOP

    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    surface = pygame.Surface(size, pygame.SRCALPHA)
    panel_y = round(size[1] * PANEL_TOP)
    face = pygame.Rect(size[0] * .35, size[1] * .1, size[0] * .3, size[1] * .43)
    for step in range(21):
        surface.fill((0, 0, 0, 0))
        scene.gesture = step / 20
        scene._draw_arms(surface)
        mask = pygame.mask.from_surface(surface)
        bodies = mask.connected_components(max(30, size[0] // 2))
        assert len(bodies) == 2
        assert all(body.get_bounding_rects()[0].bottom == panel_y for body in bodies)
        assert pygame.mask.from_surface(surface.subsurface(face)).count() == 0
        assert mask.get_bounding_rects()[0].bottom <= panel_y
    pygame.quit()


def test_gesture_changes_gradually_and_villager_does_not_wave_forever():
    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    scene.index = 1
    game.scenes.update(1 / 60)
    assert 0 < scene.gesture < .2
    game.scenes.update(1)
    assert scene.gesture > .9
    scene.index = 0
    game.scenes.update(20)
    assert scene._npc_pose() == 0
    pygame.quit()


def test_encounter_audio_fires_on_gestures_and_stops_on_skip(monkeypatch):
    from niveles._01_pradera.cinematicas.villager_scene import VillagerScene

    game = Game()
    level = LevelScene(game, 'level1')
    played, stopped = [], []

    class Channel:
        def set_volume(self, volume):
            pass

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
    game.audio.enabled = True
    scene = VillagerScene(game, level, level.talkers[0])
    game.scenes.push(level)
    game.scenes.push(scene)
    scene.time = 2
    for index in range(4):
        scene.shown = len(scene.lines[index])
        game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
        game.scenes.update(0)
        game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])
        game.scenes.update(.1)
    assert played == [('sounds/lorem_meadow.wav', -1), ('sounds/lorem_armor.wav', 0),
                      ('sounds/lorem_armor.wav', 0)]
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    game.scenes.update(0)
    assert len(stopped) == 3 and not scene.channels and game.scenes.top is level
    pygame.quit()


def test_greeting_hides_arm_roots_before_the_first_dialog_line():
    from niveles._01_pradera.cinematicas.villager_scene import INK, PANEL_TOP

    game = Game()
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    scene.time = .4
    scene.draw_presentation(game.presentation)
    y = round(game.presentation.get_height() * PANEL_TOP) + 2
    assert all(game.presentation.get_at((x, y)) == pygame.Color(INK)
               for x in range(game.presentation.get_width()))
    pygame.quit()


def test_dialog_advances_at_reader_pace_and_completion_matches_skip():
    from niveles._01_pradera.cinematicas.villager_scene import VillagerScene

    game = Game()
    game.audio.enabled = False
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    scene = interact(game, level)
    game.scenes.update(40)
    assert scene.index == 0 and game.scenes.top is scene
    for _ in scene.lines:
        for _ in range(2):
            game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
            game.scenes.update(.01)
            game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])
    game.scenes.update(2)
    assert game.scenes.top is level
    assert game.save['flags'].count(VillagerScene.FLAG) == 1
    assert level.player.facing == 1 and level.player.vel.x == 0
    pygame.quit()
