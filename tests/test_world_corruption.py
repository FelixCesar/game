"""La corrupción crece por posición sin alterar mapa, física ni legibilidad."""

import pygame
import pytest

from general.core.game import Game
from general.fx.world_corruption import corruption_at, draw_background_corruption, draw_broken_decoration
from general.scenes.level_scene import LevelScene


def test_corruption_progression_continues_from_meadow_to_castle():
    meadow = [corruption_at("level1", x, 1920) for x in (0, 400, 1000, 1920)]
    castle = [corruption_at("level2", x, 1920) for x in (0, 400, 1000, 1920)]
    assert meadow == sorted(meadow) and castle == sorted(castle)
    assert meadow == [0, 0, 0, 0]
    assert meadow[-1] == castle[0] == 0 and castle[-1] == 1
    assert corruption_at("notepad", 900, 1000) == 0


@pytest.mark.parametrize("reduced", (False, True))
def test_entire_first_level_has_no_environment_glitch(reduced):
    pygame.init()
    source = pygame.Surface((60, 70), pygame.SRCALPHA)
    source.fill("green")
    for x in (0, 400, 960, 1700):
        surface = pygame.Surface((240, 135))
        surface.fill("blue")
        draw_background_corruption(surface, "level1", 1920,
                                   pygame.Rect(x, 0, 240, 135), 2, reduced)
        draw_broken_decoration(surface, source, pygame.Rect(20, 20, 60, 70),
                               corruption_at("level1", x, 1920), x, 2, reduced)
        expected = pygame.Surface(surface.get_size())
        expected.fill("blue")
        expected.blit(source, (20, 20))
        assert pygame.image.tobytes(surface, "RGB") == pygame.image.tobytes(expected, "RGB")
    pygame.quit()


def test_reduced_effects_keeps_environment_damage_static_and_decoration_source_intact():
    pygame.init()
    source = pygame.Surface((90, 100), pygame.SRCALPHA)
    source.fill("green")
    original = pygame.image.tobytes(source, "RGBA")
    frames = []
    for time in (0, 1):
        surface = pygame.Surface((160, 140))
        surface.fill("blue")
        draw_broken_decoration(surface, source, pygame.Rect(30, 20, 90, 100), .9, 7, time, True)
        frames.append(pygame.image.tobytes(surface, "RGBA"))
    assert frames[0] == frames[1]
    assert pygame.image.tobytes(source, "RGBA") == original
    assert surface.get_at((0, 0))[:3] == (0, 0, 255)
    plain = pygame.Surface(surface.get_size());plain.fill("blue");plain.blit(source, (30, 20))
    assert frames[0] != pygame.image.tobytes(plain, "RGBA")
    pygame.quit()


@pytest.mark.parametrize("level_id", ("level1", "level2"))
def test_environment_render_changes_with_progress_without_mutating_level(level_id):
    game = Game()
    level = LevelScene(game, level_id)
    before = level.player.rect.copy()
    health = level.player.hp
    surface = pygame.Surface((480, 270))
    surface.fill("#112233")
    draw_background_corruption(surface, level_id, level.tilemap.width,
                               pygame.Rect(level.tilemap.width - 480, 0, 480, 270), 1, True)
    changed = pygame.image.tobytes(surface, "RGB") != bytes((17, 34, 51)) * (480 * 270)
    assert changed == (level_id == "level2")
    level.draw(game.surface)
    level.draw_presentation(game.presentation)
    assert level.player.rect == before and level.player.hp == health
    pygame.quit()
