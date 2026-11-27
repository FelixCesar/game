"""Dash detallado sincronizado con su temporizador, con estela opcional."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.entities.player import PlayerState
from general.scenes.level_scene import LevelScene


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_dash_poses_follow_timer_without_changing_physics(character):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    frames, height = animation_frames(game.assets, character, "dash")
    assert len(frames) == 3 and height > 400
    assert len({pygame.image.tobytes(image, "RGBA") for image, _ in frames}) == 3
    player = level.player
    player.state = PlayerState.DASH
    player.dash.start()
    player.vel.update(s.VELOCIDAD_IMPULSO, 0)
    before = player.rect.copy()
    for fraction, expected in ((1, 0), (.6, 1), (.1, 2)):
        player.dash.remaining = s.DURACION_IMPULSO * fraction
        image, _, _ = art._player_frame(level)
        assert image is art.animations["dash"][0][expected][0]
        level.draw_presentation(game.presentation)
        assert player.rect == before
        assert player.vel == (s.VELOCIDAD_IMPULSO, 0)
        assert player.dash.remaining == s.DURACION_IMPULSO * fraction
    pygame.quit()


def test_dash_trail_follows_facing_and_respects_reduced_effects():
    game = Game()
    level = LevelScene(game, "level1")
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    image = pygame.Surface((10, 10), pygame.SRCALPHA)
    image.fill("white")
    level.player.state = PlayerState.DASH
    level.player.dash.start()
    for facing in (1, -1):
        level.player.facing = facing
        surface = pygame.Surface((100, 60), pygame.SRCALPHA)
        art._draw_dash_trail(surface, image, (40, 20), level, 1)
        bounds = surface.get_bounding_rect()
        assert bounds.w > 10
        assert bounds.centerx < 45 if facing == 1 else bounds.centerx > 45
    for reduced, active in ((True, True), (False, False)):
        game.save["options"]["reduce_effects"] = reduced
        if not active:
            level.player.dash.stop()
        surface.fill((0, 0, 0, 0))
        art._draw_dash_trail(surface, image, (40, 20), level, 1)
        assert surface.get_bounding_rect().w == 0
    pygame.quit()
