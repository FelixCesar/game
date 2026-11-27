import pygame

from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene
from niveles._05_escritorio.arte.cursor_art import CursorArt


def test_cursor_original_poses_and_native_draw_preserve_source_and_position():
    game = Game()
    scene = DesktopScene(game)
    art = scene.cursor_art
    source = game.assets.image('art/escritorio/cursor_fuente_v1.png')
    before = pygame.image.tobytes(source, 'RGBA')
    assert len({pygame.image.tobytes(frame, 'RGBA') for frame in art.frames}) == 4
    scene.player.on_ground = True
    assert CursorArt.pose(scene.player, 0, False, False) == 0
    assert CursorArt.pose(scene.player, 3.5, False, False) == 1
    assert CursorArt.pose(scene.player, 0, True, False) == 3
    scene.player.on_ground = False
    assert CursorArt.pose(scene.player, 0, False, False) == 2
    assert CursorArt.pose(scene.player, 3.5, True, True) == 0
    rect = scene.player.rect.copy()
    pos = scene.cursor_pos.copy()
    assert scene.draw_presentation(game.presentation)
    assert scene.player.rect == rect and scene.cursor_pos == pos
    assert pygame.image.tobytes(source, 'RGBA') == before
    pygame.quit()
