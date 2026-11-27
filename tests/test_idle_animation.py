"""Reposo usa arte propio con apoyo estable y conserva la escala al caminar."""
from general.core.resources import resource_path

import json

import pygame
import pytest

from general.core.assets import Assets
from general.core.game import Game
from general.entities.character_art import animation_frames
from general.entities.player import PlayerState
from general.scenes.level_scene import LevelScene


def test_both_idle_sources_have_four_distinct_full_detail_frames() -> None:
    assets = Assets()
    for character in ("hombre", "mujer"):
        frames, reference_height = animation_frames(assets, character, "idle")
        assert len(frames) == 4
        assert reference_height > 400
        assert len({pygame.image.tobytes(image, "RGBA") for image, _ in frames}) == 4
        for image, pivot in frames:
            assert image.get_height() <= reference_height
            assert 0 <= pivot < image.get_width()
        walking, walk_height = animation_frames(assets, character, "run")
        # Compara alturas de presentación, no tamaños distintos de las hojas fuente.
        idle_height = frames[0][0].get_height() / reference_height
        run_height = walking[0][0].get_height() / walk_height
        assert abs(idle_height - run_height) < 0.05


def test_idle_animates_in_game_and_switches_to_walking_without_changing_physics() -> None:
    game = Game()
    level = LevelScene(game, "level1")
    original_rect = level.player.rect.copy()
    assert level.player.state == PlayerState.IDLE
    level.draw_presentation(game.presentation)
    first = pygame.image.tobytes(game.presentation, "RGB")
    level.player.animator.time = 0.3
    level.draw_presentation(game.presentation)
    assert pygame.image.tobytes(game.presentation, "RGB") != first
    level.player.state = PlayerState.RUN
    level.draw_presentation(game.presentation)
    assert level.player.rect == original_rect
    assert len(level.pradera_art.animations["idle"][0]) == 4
    assert len(level.pradera_art.animations["run"][0]) == 6
    pygame.quit()


def test_invalid_reference_height_cannot_expand_the_character_unbounded(tmp_path) -> None:
    assets = Assets()
    assets.image("art/personajes/hombre_reposo_fuente_v1.png")
    data = json.loads((resource_path('art/personajes/reposo_encuadres_v1.json', assets.root)).read_text("utf-8"))
    data["hombre"]["reference_height"] = 1
    folder = tmp_path / "art" / "personajes"
    folder.mkdir(parents=True)
    (folder / "reposo_encuadres_v1.json").write_text(json.dumps(data), encoding="utf-8")
    assets.root = tmp_path
    with pytest.raises(ValueError, match="referencia"):
        animation_frames(assets, "hombre", "idle")
