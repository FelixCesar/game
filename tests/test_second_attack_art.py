"""Segundo tajo propio; el combo válido encadena y el tardío reinicia."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.scenes.level_scene import LevelScene
from test_player_physics import FLAT, make_map, standing_player, step


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_second_attack_has_distinct_poses_and_keeps_damage_and_physics(character):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    frames, height = animation_frames(game.assets, character, "attack2")
    first, first_height = art.animations["attack"]
    assert len(frames) == 4 and height == first_height
    pixels = {pygame.image.tobytes(image, "RGBA") for image, _ in frames}
    assert len(pixels) == 4
    assert pixels.isdisjoint(pygame.image.tobytes(image, "RGBA") for image, _ in first)
    player = level.player
    player.on_ground = True
    player._try_attack()
    player.attack.update(s.ESPADA_ACTIVO_TIEMPO)
    player._try_attack()
    player._set_state(0)
    assert player.combo_step == 2
    before = player.rect.copy()
    for facing in (-1, 1):
        player.facing = facing
        sword = player.sword_rect().copy()
        for fraction, expected in ((1, 0), (.7, 1), (.4, 2), (.1, 3)):
            player.attack.remaining = s.ESPADA_ACTIVO_TIEMPO * fraction
            image, _, _ = art._player_frame(level)
            assert image is art.animations["attack2"][0][expected][0]
            level.draw_presentation(game.presentation)
            assert player.rect == before and player.sword_rect() == sword
            assert player.attack.remaining == s.ESPADA_ACTIVO_TIEMPO * fraction
            assert player.combo_step == 2
    pygame.quit()


@pytest.mark.parametrize("wait_frames,expected_step", ((8, 2), (25, 1)))
def test_combo_input_inside_window_chains_and_late_input_restarts(wait_frames, expected_step):
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    inp.press("attack")
    step(player, inp, tilemap)
    inp.release("attack")
    step(player, inp, tilemap, wait_frames)
    assert not player.attack.active
    inp.press("attack")
    step(player, inp, tilemap)
    assert player.attack.active and player.combo_step == expected_step
