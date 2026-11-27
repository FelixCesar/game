"""Aleteo legible en ambos fondos y aviso ligado a detección real."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._01_pradera.enemigos.bat import Bat
from general.scenes.level_scene import LevelScene
from niveles._01_pradera.arte.pradera_bat import BatArt


@pytest.mark.parametrize("color", (s.COLOR_CIELO, s.COLOR_CASTILLO_FONDO))
def test_four_wing_poses_are_distinct_and_readable_on_both_backgrounds(color):
    game = Game()
    art = BatArt(game.assets)
    enemy = Bat(25, 30, {}, game.assets)
    frames = []
    before = enemy.rect.copy()
    for index in range(4):
        enemy.time = (index + .1) / s.MURCIELAGO_ANIMACION_FOTOGRAMAS_SEGUNDO
        surface = pygame.Surface((400, 300));surface.fill(color)
        body = art.draw(surface, enemy, (0, 0), 6, False)
        assert surface.get_rect().contains(body)
        assert enemy.rect == before
        frames.append(pygame.image.tobytes(surface, "RGB"))
        assert surface.get_at((round(enemy.rect.centerx * 6), round(enemy.rect.centery * 6)))[:3] != color
    assert len(set(frames)) == 4
    pygame.quit()


def test_approach_warning_matches_original_detection_and_does_not_delay_chase(monkeypatch):
    game = Game()
    level = LevelScene(game, "level1")
    enemy = Bat(level.player.rect.x + 40, level.player.rect.y - 10, {}, game.assets)
    art = BatArt(game.assets)
    calls = []
    original = art.draw_warning
    monkeypatch.setattr(art, "draw_warning", lambda *args: (calls.append(True), original(*args))[1])
    before = enemy.pos.copy()
    enemy.update(1 / 60, level.player, level.tilemap)
    assert enemy.approaching
    assert (enemy.pos - before).length() == pytest.approx(s.MURCIELAGO_PICADO_VELOCIDAD / 60)
    surface = pygame.Surface((480, 270), pygame.SRCALPHA)
    art.draw(surface, enemy, (0, 0), 1, False)
    assert len(calls) == 1
    level.player.rect.x = 900
    enemy.update(1 / 60, level.player, level.tilemap)
    assert not enemy.approaching
    art.draw(surface, enemy, (0, 0), 1, True)
    assert len(calls) == 1
    pygame.quit()


def test_pradera_draws_bat_from_source_without_changing_hitbox():
    game = Game()
    level = LevelScene(game, "level1")
    bat = next(enemy for enemy in level.enemies if isinstance(enemy, Bat))
    before = bat.rect.copy()
    assert level.draw_presentation(game.presentation)
    assert isinstance(level.pradera_art.bat_art, BatArt)
    assert bat.rect == before and bat.rect.size == (12, 8)
    pygame.quit()
