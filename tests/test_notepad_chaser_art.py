import pygame
import pytest

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.arte.notepad_art import NotepadArt


@pytest.mark.parametrize('reduced', (False, True))
def test_erasing_warning_and_render_preserve_route_and_damage(reduced):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    level = LevelScene(game, 'notepad')
    chaser = level.chasers[0]
    level._fire('start_chase')
    assert level.banner_text == 'Sube: el cursor borra el texto'
    chaser.y = 800
    assert NotepadArt.erasing(level, 784) == .5
    assert NotepadArt.erasing(level, 752) == 0
    assert NotepadArt.erasing(level, 816) == 0
    before = [row[:] for row in level.tilemap.layers['platforms']]
    hp = level.player.hp
    assert level.draw_presentation(game.presentation)
    assert before == level.tilemap.layers['platforms'] and level.player.hp == hp
    level.player.rect.bottom = 700
    level._chase(1 / 60)
    assert all(level.tilemap.layers['platforms'][row] == before[row] for row in range(49))
    assert level.player.hp == hp
    pygame.quit()


def test_chaser_front_is_always_visible_and_reduced_pattern_does_not_move():
    game = Game()
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'notepad')
    assert level.draw_presentation(game.presentation)
    level._fire('start_chase')
    chaser = level.chasers[0]
    chaser.y = 800
    outputs = []
    for time in (0, .4, .8):
        level.time = time
        image = pygame.Surface((480, 270))
        image.fill('#F6F4ED')
        level.notepad_art.draw_chasers(image, level, (0, 660))
        assert image.get_at((100, 140))[:3] == (165, 61, 83)
        outputs.append(pygame.image.tobytes(image, 'RGB'))
    assert outputs[0] == outputs[1] == outputs[2]
    pygame.quit()


def test_reload_after_death_restores_platforms_chaser_and_trigger_from_checkpoint():
    game = Game()
    level = LevelScene(game, 'notepad')
    original = [[bool(cell) for cell in row] for row in level.tilemap.layers['platforms']]
    level.checkpoint = level.checkpoints[0].respawn_point
    level._fire('start_chase')
    level.player.rect.bottom = 700
    level._chase(3)
    assert original != [[bool(cell) for cell in row] for row in level.tilemap.layers['platforms']]
    level._load()
    assert original == [[bool(cell) for cell in row] for row in level.tilemap.layers['platforms']]
    assert not level.chasers[0].active
    assert level.chasers[0].y == level.chasers[0].start_y
    assert not next(t for t in level.triggers if t.event == 'start_chase').fired
    assert level.player.rect.topleft == tuple(round(v) for v in level.checkpoint)
    pygame.quit()
