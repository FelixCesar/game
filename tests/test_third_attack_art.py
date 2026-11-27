"""Remate visual sin cambiar daño, recuperación ni retorno al movimiento."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.scenes.level_scene import LevelScene
from test_player_physics import FLAT, make_map, standing_player, step


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_finisher_poses_follow_third_swing_without_mutating_combat(character):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    frames, height = animation_frames(game.assets, character, "attack3")
    assert len(frames) == 4 and height > 400
    assert len({pygame.image.tobytes(image, "RGBA") for image, _ in frames}) == 4
    player = level.player
    player.on_ground = True
    for _ in range(3):
        player.attack.update(s.ESPADA_ACTIVO_TIEMPO)
        player._try_attack()
    player._set_state(0)
    assert player.combo_step == 0 and player.attack_cooldown.active
    before = player.rect.copy()
    cooldown = player.attack_cooldown.remaining
    for facing in (-1, 1):
        player.facing = facing
        sword = player.sword_rect().copy()
        for fraction, expected in ((1, 0), (.7, 1), (.4, 2), (.1, 3)):
            player.attack.remaining = s.ESPADA_ACTIVO_TIEMPO * fraction
            assert art._player_frame(level)[0] is art.animations["attack3"][0][expected][0]
            level.draw_presentation(game.presentation)
            assert player.rect == before and player.sword_rect() == sword
            assert player.attack.remaining == s.ESPADA_ACTIVO_TIEMPO * fraction
            assert player.attack_cooldown.remaining == cooldown and player.combo_step == 0
    player.attack.stop()
    player._set_state(0)
    assert player.sword_rect() is None
    assert art._player_frame(level)[0] is art.animations["idle"][0][0][0]
    pygame.quit()


def test_finisher_cooldown_blocks_fourth_swing_but_allows_running_then_restarts():
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    for _ in range(3):
        inp.press("attack")
        step(player, inp, tilemap)
        inp.release("attack")
        step(player, inp, tilemap, 8)
    assert player.combo_step == 0 and not player.attack.active
    assert player.attack_cooldown.active
    inp.press("attack")
    inp.press("right")
    before = player.rect.x
    step(player, inp, tilemap, 5)
    assert not player.attack.active and player.rect.x > before
    assert player.state.value == "run"
    inp.release("attack")
    step(player, inp, tilemap, 25)
    assert not player.attack_cooldown.active
    inp.press("attack")
    step(player, inp, tilemap)
    assert player.combo_step == 1 and player.attack.active
