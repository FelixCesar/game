"""El primer tajo conserva sus tiempos y muestra el alcance de daño real."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.entities.player import PlayerState
from general.scenes.level_scene import LevelScene
from niveles._01_pradera.arte.pradera_art import PraderaArt


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_first_attack_poses_follow_damage_timer_and_leave_combo_unchanged(character):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    frames, height = animation_frames(game.assets, character, "attack")
    assert len(frames) == 4 and height > 400
    assert len({pygame.image.tobytes(image, "RGBA") for image, _ in frames}) == 4
    player = level.player
    player.on_ground = True
    player._try_attack()
    player._set_state(0)
    assert player.combo_step == 1
    before = player.rect.copy()
    for facing in (-1, 1):
        player.facing = facing
        sword = player.sword_rect().copy()
        for fraction, expected in ((1, 0), (.7, 1), (.4, 2), (.1, 3)):
            player.attack.remaining = s.ESPADA_ACTIVO_TIEMPO * fraction
            image, _, _ = art._player_frame(level)
            assert image is art.animations["attack"][0][expected][0]
            level.draw_presentation(game.presentation)
            assert player.rect == before
            assert player.sword_rect() == sword
            assert player.attack.remaining == s.ESPADA_ACTIVO_TIEMPO * fraction
            assert player.combo_step == 1
    player.attack.stop()
    player._set_state(0)
    assert player.sword_rect() is None
    assert art._player_frame(level)[0] is art.animations["idle"][0][0][0]
    player._try_attack()
    player._set_state(0)
    assert player.combo_step == 2 and player.state == PlayerState.ATTACK
    assert art._player_frame(level)[0] is art.animations["attack2"][0][0][0]
    pygame.quit()


@pytest.mark.parametrize("facing", (-1, 1))
def test_slash_arc_stays_within_damage_area_and_faces_forward(facing):
    surface = pygame.Surface((180, 140), pygame.SRCALPHA)
    sword = pygame.Rect(40, 40, 84, 60)
    PraderaArt._draw_sword_arc(surface, sword, facing, 6)
    bounds = surface.get_bounding_rect()
    assert bounds.w > 0 and bounds.h > 20
    assert sword.contains(bounds)
    assert bounds.centerx > sword.centerx if facing == 1 else bounds.centerx < sword.centerx
