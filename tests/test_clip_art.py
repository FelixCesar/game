"""Clip detallado sigue duración real y mantiene señal sin efectos intensos."""

import pygame
import pytest

from general.core.game import Game
from general.entities.character_art import animation_frames
from general.scenes.level_scene import LevelScene


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_clip_poses_follow_active_timer_without_changing_collision_or_cost(character):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    frames, height = animation_frames(game.assets, character, "glitch")
    assert len(frames) == 3 and height > 400
    assert len({pygame.image.tobytes(image, "RGBA") for image, _ in frames}) == 3
    player = level.player
    player.unlock("clip")
    player._use_glitch(level.tilemap)
    clip = next(g for g in player.glitches if g.name == "clip")
    assert clip.active and player.clipping
    player._set_state(0)
    before, stability = player.rect.copy(), player.stability.value
    for fraction, expected in ((1, 0), (.5, 1), (.1, 2)):
        clip.active_timer.remaining = clip.duration * fraction
        assert art._player_frame(level)[0] is art.animations["glitch"][0][expected][0]
        level.draw_presentation(game.presentation)
        assert player.rect == before and player.clipping
        assert player.stability.value == stability
        assert clip.active_timer.remaining == clip.duration * fraction
    clip.update(clip.duration, player, level.tilemap)
    player._set_state(0)
    assert not player.clipping and not clip.active
    assert art._player_frame(level)[0] is not art.animations["glitch"][0][2][0]
    pygame.quit()


@pytest.mark.parametrize("facing", (-1, 1))
def test_clip_outline_remains_with_reduced_effects_and_trail_follows_direction(facing):
    game = Game()
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    player = level.player
    player.clipping = True
    player.facing = facing
    image = pygame.Surface((10, 10), pygame.SRCALPHA)
    image.fill("white")
    original = pygame.image.tobytes(image, "RGBA")
    bounds = []
    for reduced in (False, True):
        game.save["options"]["reduce_effects"] = reduced
        surface = pygame.Surface((100, 60), pygame.SRCALPHA)
        art._draw_clip_effect(surface, image, (40, 20), level, 1)
        bounds.append(surface.get_bounding_rect())
        assert bounds[-1].w > 10
        assert pygame.image.tobytes(image, "RGBA") == original
    assert bounds[0].w > bounds[1].w
    assert bounds[0].left < bounds[1].left if facing == 1 else bounds[0].right > bounds[1].right
    for active, dead in ((False, False), (True, True)):
        player.clipping = active
        player.hp = 0 if dead else 5
        surface.fill((0, 0, 0, 0))
        art._draw_clip_effect(surface, image, (40, 20), level, 1)
        assert surface.get_bounding_rect().w == 0
    pygame.quit()
