"""Aldeano y carteles detallados, con indicaciones compatibles con los diálogos."""

import pygame
import pytest

from general.core.game import Game
from general.scenes.dialog_scene import DialogScene
from general.scenes.level_scene import LevelScene
from niveles._01_pradera.arte.pradera_talkers import TalkerArt


def test_villager_has_two_distinct_poses_and_attention_does_not_change_hitbox():
    game = Game()
    level = LevelScene(game, "level1")
    art = TalkerArt(game.assets)
    assert len(art.npc_frames) == 2
    assert pygame.image.tobytes(art.npc_frames[0][0], "RGBA") != (
        pygame.image.tobytes(art.npc_frames[1][0], "RGBA")
    )
    npc = level.talkers[0]
    before = npc.rect.copy()
    frames = []
    for near in (False, True):
        surface = pygame.Surface((480, 270), pygame.SRCALPHA)
        art.draw(surface, npc, (0, 0), 1, near, npc.rect.left - 10)
        frames.append(pygame.image.tobytes(surface, "RGBA"))
    assert frames[0] != frames[1] and npc.rect == before
    pygame.quit()


@pytest.mark.parametrize("index", (0, 1))
def test_talker_opens_original_dialog_and_prompt_hides_while_dialog_is_open(index, monkeypatch):
    game = Game()
    level = LevelScene(game, "level1")
    game.scenes.push(level)
    talker = level.talkers[index]
    level.player.rect.midbottom = (talker.rect.left - 1, talker.rect.bottom)
    level.player.pos.update(level.player.rect.topleft)
    assert level._talker_near() is talker
    level.draw_presentation(game.presentation)
    calls = []
    original = level.pradera_art.talker_art.draw_prompt
    monkeypatch.setattr(level.pradera_art.talker_art, "draw_prompt",
                        lambda *args: (calls.append(True), original(*args))[1])
    level.draw_presentation(game.presentation)
    assert len(calls) == 1
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)])
    game.scenes.update(1 / 60)
    assert isinstance(game.scenes.top, DialogScene)
    dialog_id = "lorem_intro" if index == 0 else talker.dialog_id
    assert game.scenes.top.lines == game.assets.dialog(dialog_id)
    game.scenes.draw(game.surface, game.presentation)
    assert len(calls) == 1
    pygame.quit()


def test_prompt_stays_on_screen_and_above_actor():
    game = Game()
    art = TalkerArt(game.assets)
    surface = pygame.Surface((300, 200), pygame.SRCALPHA)
    body = pygame.Rect(0, 100, 40, 80)
    rect = art.draw_prompt(surface, body, "Hablar", 3)
    assert surface.get_rect().contains(rect)
    assert rect.bottom < body.top
    assert pygame.mask.from_surface(surface.subsurface(body)).count() == 0
    pygame.quit()
