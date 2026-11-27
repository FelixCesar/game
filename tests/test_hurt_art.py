"""Daño visual sigue los temporizadores reales y respeta reducción de efectos."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.scenes.level_scene import LevelScene


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_hurt_poses_keep_knockback_health_and_protection(character):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    frames, height = animation_frames(game.assets, character, "hurt")
    assert len(frames) == 2 and height > 400
    assert pygame.image.tobytes(frames[0][0], "RGBA") != pygame.image.tobytes(frames[1][0], "RGBA")
    player = level.player
    assert player.take_damage(1, player.rect.centerx + 20)
    player._set_state(0)
    assert player.vel == (-s.RETROCESO[0], s.RETROCESO[1])
    before = player.rect.copy()
    for remaining, expected in ((s.HERIDA_TIEMPO, 0), (s.HERIDA_TIEMPO * .2, 1)):
        player.hurt.remaining = remaining
        assert art._player_frame(level)[0] is art.animations["hurt"][0][expected][0]
        level.draw_presentation(game.presentation)
        assert player.rect == before
        assert player.hp == s.VIDA_MAXIMA - 1
        assert player.vel == (-s.RETROCESO[0], s.RETROCESO[1])
        assert player.hurt.remaining == remaining
        assert player.invincible.remaining == s.INVENCIBILIDAD_TIEMPO
        assert not player.take_damage(1, player.rect.centerx - 20)
    player.hurt.stop()
    player.stun.start()
    player._set_state(0)
    assert art._player_frame(level)[0] is art.animations["hurt"][0][1][0]
    player.invincible.stop()
    assert player.take_damage(1, player.rect.centerx - 20)
    pygame.quit()


@pytest.mark.parametrize("reduced", (False, True))
def test_protection_visibility_ends_with_timer_and_reduced_effects_stays_visible(reduced):
    game = Game()
    game.save["options"]["reduce_effects"] = reduced
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    player = level.player
    player.invincible.start()
    alphas = []
    for remaining in (.95, .85, .75):
        player.invincible.remaining = remaining
        alphas.append(art._player_alpha(level))
    if reduced:
        assert len(set(alphas)) == 1 and 0 < alphas[0] < 255
    else:
        assert 0 in alphas and 255 in alphas
    player.invincible.stop()
    assert art._player_alpha(level) == 255
    player.invincible.start()
    player.hp = 0
    assert art._player_alpha(level) == 255
    pygame.quit()
