import pygame
import pytest

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._00_inicio.cinematicas.opening_scene import OpeningScene, CURSOR_SOURCE, SCREEN
from niveles._00_inicio.arte.prologue_actor import PrologueActor


@pytest.mark.parametrize('time,pose', ((7,0),(8.1,1),(9.1,2),(9.6,3),(10.2,4),(10.8,5),(11.4,None)))
def test_forcejeo_uses_six_poses_then_empty_room(time, pose):
    assert OpeningScene.absorption_pose(time) == pose


def test_new_sheets_are_native_and_do_not_modify_source():
    game = Game()
    opening = OpeningScene(game, LevelScene(game, 'level1'))
    assert len(opening.actor.frames) == 6 and len(opening.cursor_frames) == 4
    assert all(frame.get_height() > 700 for frame in opening.actor.frames.values())
    assert opening.cursor_height > 250
    originals = {path: pygame.image.tobytes(game.assets.image(path), 'RGBA')
                 for path in (*PrologueActor.SOURCES, CURSOR_SOURCE)}
    for time in (4.8,5.3,6.6,8.2,9.5,10.2,10.9,11.4):
        opening.time = time
        opening.draw_presentation(game.presentation)
    for path, original in originals.items():
        assert original == pygame.image.tobytes(game.assets.image(path), 'RGBA')
    surface = pygame.Surface((480,270),pygame.SRCALPHA)
    opening.time = 11.4
    opening._person(surface)
    assert not surface.get_bounding_rect()
    pygame.quit()


def test_cursor_hesitates_then_clicks_and_reduced_effects_keep_plain_pose():
    game = Game()
    opening = OpeningScene(game, LevelScene(game,'level1'))
    for time, pose in ((4,0),(4.8,1),(5.3,2),(6,0),(6.6,3),(7,0)):
        opening.time = time
        assert opening.cursor_pose() == pose
    game.save['options']['reduce_effects'] = True
    opening.time = 5.3
    assert opening.cursor_pose() == 0
    opening.time = 6.6
    assert opening.cursor_pose() == 3
    pygame.quit()


@pytest.mark.parametrize('reduced', (False, True))
def test_person_is_foreground_scale_and_does_not_look_like_a_miniature(reduced):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    opening = OpeningScene(game, LevelScene(game, 'level1'))
    surface = pygame.Surface((1440,810), pygame.SRCALPHA)
    opening.time = .5
    opening._person(surface)
    person = surface.get_bounding_rect(min_alpha=200)
    assert person.width >= SCREEN.w * 3 * .75
    assert person.top <= SCREEN.top * 3
    assert person.bottom == surface.get_height()
    opening.time = 10.9
    surface.fill((0,0,0,0))
    opening._person(surface)
    assert surface.get_bounding_rect().width > 0
    pygame.quit()
