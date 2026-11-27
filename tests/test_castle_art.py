"""Castillo detallado con paredes normales/Clip distinguibles y mapa intacto."""

import pygame

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._02_castillo.arte.castle_art import CastleArt


def test_castle_uses_native_art_and_preserves_map_and_player():
    game = Game()
    level = LevelScene(game, "level2")
    before = {name: tuple(tuple(row) for row in rows) for name, rows in level.tilemap.layers.items()}
    rect = level.player.rect.copy()
    assert level.draw_presentation(game.presentation)
    assert isinstance(level.castle_art, CastleArt)
    assert level.player.rect == rect
    expected = pygame.transform.scale(game.presentation, game.surface.get_size())
    assert pygame.image.tobytes(level.last_frame, "RGB") == pygame.image.tobytes(expected, "RGB")
    assert all(tuple(tuple(row) for row in rows) == before[name]
               for name, rows in level.tilemap.layers.items())
    pygame.quit()


def test_missing_castle_art_falls_back_without_stopping_game(tmp_path):
    game = Game()
    level = LevelScene(game, "level2")
    game.assets.root = tmp_path
    assert level.draw_presentation(game.presentation) is False
    assert level.castle_art is False
    level.draw(game.surface)
    pygame.quit()


def test_clip_wall_has_different_silhouette_without_flashing():
    game = Game()
    level = LevelScene(game, "level2")
    art = CastleArt(game.assets)
    masks = []
    for kind in ("solid", "glitch_walls"):
        surface = pygame.Surface((120, 120), pygame.SRCALPHA)
        art.draw_tile(surface, kind, pygame.Rect(12, 12, 96, 96))
        masks.append(pygame.mask.from_surface(surface))
    assert masks[1].count() < masks[0].count() * .9
    assert masks[1].count() > masks[0].count() * .4
    game.save["options"]["reduce_effects"] = True
    frames = []
    for time in (0, 2):
        level.time = time
        level.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation, "RGB"))
    assert frames[0] == frames[1]
    pygame.quit()


def test_native_castle_keeps_clip_only_collision_and_thin_platforms():
    game = Game()
    level = LevelScene(game, "level2")
    art = CastleArt(game.assets)
    entire = pygame.Rect(0, 0, level.tilemap.width, level.tilemap.height)
    wall = level.tilemap.tiles_in("glitch_walls", entire)[0]
    assert wall in level.tilemap.solids_in(wall)
    assert wall not in level.tilemap.solids_in(wall, False)
    surface = pygame.Surface((120, 120), pygame.SRCALPHA)
    art.draw_tile(surface, "platforms", pygame.Rect(12, 12, 96, 96))
    assert surface.get_bounding_rect().bottom <= 36
    assert pygame.mask.from_surface(surface.subsurface((12, 40, 96, 70))).count() == 0
    pygame.quit()
