"""Poses aéreas corresponden a velocidad y estado sin cambiar el salto físico."""

import pygame
import pytest

import settings as s
from general.core.assets import Assets
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.entities.player import PlayerState
from general.scenes.level_scene import LevelScene


def test_air_sources_have_two_poses_per_state_and_common_body_scale() -> None:
    for character in ("hombre", "mujer"):
        jump, jump_height = animation_frames(Assets(), character, "jump")
        fall, fall_height = animation_frames(Assets(), character, "fall")
        assert len(jump) == len(fall) == 2
        assert jump_height == fall_height > 400
        assert len({pygame.image.tobytes(image, "RGBA") for image, _ in jump + fall}) == 4
        assert all(image.get_height() == jump_height for image, _ in jump + fall)


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_air_pose_follows_vertical_speed_and_render_does_not_modify_physics(character) -> None:
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    before = level.player.rect.copy()
    for state, speed, expected in (
        (PlayerState.JUMP, s.FUERZA_SALTO, 0),
        (PlayerState.JUMP, -10, 1),
        (PlayerState.FALL, 10, 0),
        (PlayerState.FALL, s.VELOCIDAD_CAIDA_MAXIMA, 1),
    ):
        level.player.state = state
        level.player.vel.y = speed
        level.player.animator.time = 100
        image, _, _ = art._player_frame(level)
        assert image is art.animations[state.value][0][expected][0]
        level.draw_presentation(game.presentation)
        assert level.player.rect == before
        assert level.player.vel.y == speed
        assert level.player.rect.size == (10, 14)
    pygame.quit()
