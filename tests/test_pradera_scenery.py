"""Decoración apoyada en tierra y fondo distante sin cambios de colisión."""

import pygame

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._01_pradera.arte.pradera_art import PraderaArt, VIEW_SIZE


def test_scenery_roots_rest_on_earth_and_never_on_one_way_platforms():
    game = Game()
    level = LevelScene(game, "level1")
    art = PraderaArt(game.assets, level.tilemap)
    assert len(art.decorations) > 12
    assert {name for name, _ in art.decorations} >= {"tree", "ruin", "fern", "flowers", "moss"}
    for _, rect in art.decorations:
        assert any(kind == "earth" and block.top == rect.bottom
                   and block.left <= rect.centerx < block.right for kind, block in art.blocks)
    pygame.quit()


def test_background_moves_slowly_with_camera_and_freezes_with_reduced_effects():
    game = Game()
    level = LevelScene(game, "level1")
    art = PraderaArt(game.assets, level.tilemap)
    source = pygame.image.tobytes(art.background, "RGB")
    for reduced in (False, True):
        frames = []
        for x in (0, 900):
            surface = pygame.Surface((480, 270))
            art._draw_distant_background(surface, pygame.Rect(x, 0, *VIEW_SIZE),
                                         level.tilemap.width, reduced)
            frames.append(pygame.image.tobytes(surface, "RGB"))
        assert (frames[0] == frames[1]) == reduced
    assert pygame.image.tobytes(art.background, "RGB") == source
    pygame.quit()


def test_scenery_render_preserves_collision_and_visual_props_stay_behind_player():
    game = Game()
    level = LevelScene(game, "level1")
    before = {name: tuple(tuple(row) for row in rows) for name, rows in level.tilemap.layers.items()}
    rect = level.player.rect.copy()
    assert level.draw_presentation(game.presentation)
    assert level.player.rect == rect
    assert all(tuple(tuple(row) for row in rows) == before[name]
               for name, rows in level.tilemap.layers.items())
    assert level.pradera_art.ruin.get_alpha() < 255
    pygame.quit()
