"""Desintegración completa antes de un único reintento, con apariencia restaurada."""

import pygame
import pytest

import settings as s
from general.core.assets import Assets
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.scenes.death_scene import DeathScene
from general.scenes.level_scene import LevelScene


def test_death_sources_have_six_distinct_frames_and_nearly_disappear():
    pygame.init()
    pygame.display.set_mode((1, 1))
    for character in ("hombre", "mujer"):
        frames, height = animation_frames(Assets(), character, "death")
        assert len(frames) == 6 and height > 400
        assert len({pygame.image.tobytes(image, "RGBA") for image, _ in frames}) == 6
        assert len({image.get_size() for image, _ in frames}) == 1
        assert pygame.mask.from_surface(frames[-1][0]).count() < (
            pygame.mask.from_surface(frames[0][0]).count() / 10
        )
    pygame.quit()


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_death_timer_selects_frames_then_single_dialog_and_retry_restores(character, monkeypatch):
    game = Game()
    game.save["character"] = character
    level = LevelScene(game, "level1")
    game.scenes.push(level)
    level.draw_presentation(game.presentation)
    art = level.pradera_art
    assert level.player.take_damage(s.VIDA_MAXIMA, level.player.rect.centerx + 10)
    level.dying = True
    level.death_timer.start()
    for index in range(6):
        remaining = s.MUERTE_ESPERA * (1 - (index + .1) / 6)
        level.death_timer.remaining = remaining
        before = level.player.rect.copy()
        assert art._player_frame(level)[0] is art.animations["death"][0][index][0]
        level.draw_presentation(game.presentation)
        assert level.death_timer.remaining == remaining and level.player.rect == before
    count = []
    original_push = game.scenes.push
    def record_push(scene):
        count.append(scene)
        original_push(scene)
    monkeypatch.setattr(game.scenes, "push", record_push)
    level.death_timer.start()
    for _ in range(int(s.MUERTE_ESPERA * 60) + 10):
        game.scenes.update(1 / 60)
    assert len(count) == 1 and isinstance(game.scenes.top, DeathScene)
    assert art._player_alpha(level) == 0
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    game.scenes.update(1 / 60)
    assert game.scenes.top is level and level.player.hp == s.VIDA_MAXIMA
    assert not level.dying and not level.death_timer.active
    assert game.save["character"] == character
    level.draw_presentation(game.presentation)
    assert level.pradera_art._player_alpha(level) == 255
    assert not level.player.invincible.active
    pygame.quit()
