"""Clip atraviesa glitch_walls (no paredes normales) y nunca deja a Pix dentro de un sólido."""

import pygame

import settings as s
from general.core.game import Game
from general.glitches.clip import Clip
from general.scenes.level_scene import LevelScene
from general.scenes.options_scene import OptionsScene
from general.scenes.title_scene import TitleScene
from test_player_physics import FLOOR_TOP, T, make_map, standing_player, step

GLITCH_WALL = ["." * 20] * 7 + ["..........G........."] * 2 + ["#" * 20]
SOLID_WALL = ["." * 20] * 7 + ["..........#........."] * 2 + ["#" * 20]
WALL_X = 10 * T


def run_into_wall(rows: list[str], use_clip: bool) -> int:
    tilemap = make_map(rows)
    player, inp = standing_player(tilemap, x=7 * T)
    player.unlock("clip")
    inp.press("right")
    if use_clip:
        inp.press("glitch")
    step(player, inp, tilemap, 90)
    assert not tilemap.solids_in(player.rect)
    return player.rect.left


def test_blocked_by_glitch_wall_without_clip() -> None:
    assert run_into_wall(GLITCH_WALL, use_clip=False) < WALL_X


def test_clip_passes_glitch_wall() -> None:
    assert run_into_wall(GLITCH_WALL, use_clip=True) > WALL_X + T


def test_clip_does_not_pass_normal_wall() -> None:
    assert run_into_wall(SOLID_WALL, use_clip=True) < WALL_X


def test_clip_ending_inside_wall_always_pushes_out() -> None:
    thick = ["." * 20] * 5 + ["......GGG..........."] * 4 + ["#" * 20]
    tilemap = make_map(thick)
    for x in range(6 * T - 9, 9 * T):
        for y in range(5 * T - 13, FLOOR_TOP - 13, 3):
            player, _ = standing_player(make_map(["." * 20] * 9 + ["#" * 20]))
            player.rect.topleft = (x, y)
            player.pos.update(x, y)
            clip = Clip()
            clip.try_activate(player, tilemap)
            clip.update(s.CLIP_DURACION + 0.01, player, tilemap)
            assert not player.clipping
            assert not tilemap.solids_in(player.rect), (x, y)


def test_unlock_trigger_and_options_toggle() -> None:
    game = Game()
    game.scenes.push(TitleScene(game))
    level = LevelScene(game, "test")
    game.scenes.push(level)
    trigger = next(t for t in level.triggers if t.event == "unlock_clip")
    level.player.rect.center = trigger.rect.center
    level.player.pos.update(level.player.rect.topleft)
    game.tick()
    assert level.player.glitch and level.player.glitch.name == "clip"
    assert "clip" in game.save["glitches"]

    before = game.reduce_effects
    game.scenes.push(OptionsScene(game))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    game.tick()
    assert game.reduce_effects is not before
    pygame.quit()
