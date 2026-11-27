"""Bordes de terreno y plataformas detallados sin alterar mapas ni colisiones."""

import pygame
import pytest

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._01_pradera.arte.pradera_terrain import PraderaTerrain


@pytest.mark.parametrize("height", (16, 48, 96))
def test_terrain_draw_stays_inside_collision_rectangle_and_preserves_source(height):
    game = Game()
    terrain = PraderaTerrain(game.assets)
    source = game.assets.image("art/pradera/terreno_fuente_v2.png")
    before = pygame.image.tobytes(source, "RGBA")
    surface = pygame.Surface((280, 340), pygame.SRCALPHA)
    rect = pygame.Rect(20, 20, 220, height * 3)
    terrain.draw(surface, "earth", rect, 3)
    assert rect.contains(surface.get_bounding_rect())
    assert surface.get_bounding_rect().w == rect.w
    assert pygame.image.tobytes(source, "RGBA") == before
    pygame.quit()


def test_one_way_platform_keeps_open_space_below_and_caps_at_both_ends():
    game = Game()
    terrain = PraderaTerrain(game.assets)
    surface = pygame.Surface((260, 160), pygame.SRCALPHA)
    rect = pygame.Rect(20, 40, 220, 48)
    terrain.draw(surface, "wood", rect, 3)
    assert surface.get_bounding_rect().bottom <= rect.top + 18
    assert surface.get_bounding_rect().left >= rect.left
    assert surface.get_bounding_rect().right <= rect.right
    assert pygame.mask.from_surface(surface.subsurface((20, 70, 220, 70))).count() == 0
    pygame.quit()


def test_grass_band_has_same_pixels_on_shallow_and_deep_ground():
    game = Game()
    terrain = PraderaTerrain(game.assets)
    bands = []
    for height in (48, 288):
        surface = pygame.Surface((260, 320), pygame.SRCALPHA)
        terrain.draw(surface, "earth", pygame.Rect(20, 10, 220, height), 3)
        bands.append(pygame.image.tobytes(surface.subsurface((20, 10, 220, 12)), "RGBA"))
    assert bands[0] == bands[1]
    pygame.quit()


def test_terrain_variants_do_not_change_map_cells_or_collision_coverage():
    game = Game()
    level = LevelScene(game, "level1")
    before = {name: tuple(tuple(row) for row in rows) for name, rows in level.tilemap.layers.items()}
    player = level.player.rect.copy()
    level.draw_presentation(game.presentation)
    assert level.tilemap.layers.keys() == before.keys()
    assert all(tuple(tuple(row) for row in rows) == before[name]
               for name, rows in level.tilemap.layers.items())
    assert level.player.rect == player
    assert isinstance(level.pradera_art.terrain, PraderaTerrain)
    pygame.quit()


def test_ruins_replace_gray_blocks_with_texture_inside_original_bounds():
    game = Game()
    terrain = PraderaTerrain(game.assets)
    surface = pygame.Surface((220, 180), pygame.SRCALPHA)
    dest = pygame.Rect(20, 20, 144, 96)
    terrain.draw(surface, "stone", dest, 3)
    assert dest.contains(surface.get_bounding_rect())
    colors = pygame.surfarray.array3d(surface.subsurface(dest)).reshape(-1, 3)
    assert len({tuple(color) for color in colors}) > 20
    assert surface.get_at(dest.center)[:3] != (132, 128, 139)
    pygame.quit()
