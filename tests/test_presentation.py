"""El render detallado conserva la física lógica y las escenas superpuestas."""

import pygame

from general.core.scene_manager import SceneManager
from general.scenes.base_scene import Scene


def test_detailed_scene_keeps_overlay_above_art() -> None:
    class Detailed(Scene):
        def draw(self, surface):
            surface.fill("red")

        def draw_presentation(self, surface):
            surface.fill("blue")
            return True

    class Overlay(Scene):
        transparent = True

        def draw(self, surface):
            surface.fill("green", (0, 0, 1, 1))

    scenes = SceneManager()
    scenes.push(Detailed(None))
    scenes.push(Overlay(None))
    logical = pygame.Surface((4, 4))
    detailed = pygame.Surface((12, 12))
    scenes.draw(logical, detailed)
    assert logical.get_at((3, 3)) == pygame.Color("red")
    assert detailed.get_at((10, 10)) == pygame.Color("blue")
    assert detailed.get_at((1, 1)) == pygame.Color("green")


def test_ordinary_scene_scales_without_detailed_renderer() -> None:
    class Ordinary(Scene):
        def draw(self, surface):
            surface.fill("orange")

    scenes = SceneManager()
    scenes.push(Ordinary(None))
    detailed = pygame.Surface((12, 12))
    scenes.draw(pygame.Surface((4, 4)), detailed)
    assert detailed.get_at((8, 8)) == pygame.Color("orange")


def test_pradera_art_keeps_collision_coverage_and_gameplay() -> None:
    from general.core.game import Game
    from general.scenes.level_scene import LevelScene
    from niveles._01_pradera.arte.pradera_art import PraderaArt
    from test_player_physics import FakeInput

    game = Game()
    level = LevelScene(game, "level1")
    art = PraderaArt(game.assets, level.tilemap)
    expected_all = {(x, y) for name in ("solid", "platforms")
                    for y, row in enumerate(level.tilemap.layers[name])
                    for x, image in enumerate(row) if image}
    actual_all = {(x, y) for _, rect in art.blocks
                  for y in range(rect.top // 16, rect.bottom // 16)
                  for x in range(rect.left // 16, rect.right // 16)}
    assert actual_all == expected_all
    rect_before = level.player.rect.copy()
    assert level.draw_presentation(game.presentation)
    assert level.player.rect == rect_before
    assert level.player.rect.size == (10, 14)
    old_tree = art.tree
    assert old_tree.get_at((750, 750)).a == 0
    assert game.presentation.get_size() == (1440, 810)
    inp = FakeInput()
    inp.press("right")
    for _ in range(20):
        level.player.update(1 / 60, inp, level.tilemap)
    assert level.player.rect.x > rect_before.x
    level.restart()
    assert level.pradera_art is None
    pygame.quit()


def test_missing_art_falls_back_without_stopping_game(tmp_path) -> None:
    from general.core.game import Game
    from general.scenes.level_scene import LevelScene

    game = Game()
    level = LevelScene(game, "level1")
    game.assets.root = tmp_path
    assert level.draw_presentation(game.presentation) is False
    assert level.pradera_art is False
    pygame.quit()


def test_sparse_overlay_matches_full_scaling() -> None:
    from niveles._01_pradera.arte.pradera_art import PraderaArt

    layer = pygame.Surface((40, 30), pygame.SRCALPHA)
    layer.fill((190, 30, 70, 150), (3, 5, 12, 8))
    layer.fill((0, 0, 0, 255), (12, 11, 3, 5))
    expected = pygame.Surface((120, 90))
    expected.fill("blue")
    actual = expected.copy()
    expected.blit(pygame.transform.scale(layer, expected.get_size()), (0, 0))
    PraderaArt._overlay(actual, layer)
    assert pygame.image.tobytes(actual, "RGB") == pygame.image.tobytes(expected, "RGB")
