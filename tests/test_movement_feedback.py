"""Polvo e impacto acompañan eventos reales y no sobreviven al reinicio."""

import random

import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._02_castillo.enemigos.missing_guard import MissingGuard
from general.fx.particles import Particles
from general.scenes.level_scene import LevelScene
from niveles._05_escritorio.escena import DesktopScene


def test_ground_burst_starts_upward_and_expires():
    particles = Particles(random.Random(3))
    particles.emit((10, 20), 5, ((200, 180, 140),), speed=20, life=.2, upward=True)
    assert len(particles.items) == 5
    assert all(p.vel.y <= 0 for p in particles.items)
    particles.update(.3)
    assert not particles.items


def test_particles_do_not_paint_solid_or_platform_regions():
    particles = Particles(random.Random(2))
    particles.emit((10, 20), 4, ((255, 255, 255),))
    surface = pygame.Surface((40, 40), pygame.SRCALPHA)
    particles.draw(surface, (0, 0), (pygame.Rect(8, 18, 8, 8),))
    assert pygame.mask.from_surface(surface).count() == 0
    particles.draw(surface, (0, 0))
    assert pygame.mask.from_surface(surface).count() > 0


@pytest.mark.parametrize("reduced", (False, True))
def test_running_and_landing_feedback_is_bounded_and_retry_clears(reduced):
    game = Game()
    game.save["options"]["reduce_effects"] = reduced
    level = LevelScene(game, "level1")
    player = level.player
    player.on_ground = True
    player.vel.x = s.VELOCIDAD_CAMINAR
    player.state = type(player.state).RUN
    level.particles.movement_feedback(player, True, 0, .016, reduced)
    assert len(level.particles.items) == (0 if reduced else 2)
    level.particles.movement_feedback(player, True, 0, .016, reduced)
    assert len(level.particles.items) == (0 if reduced else 2)
    level.particles.items.clear()
    player.vel.x = 0
    level.particles.movement_feedback(player, False, 120, .016, reduced)
    assert len(level.particles.items) == (1 if reduced else 5)
    assert all(abs(p.pos.x - player.rect.centerx) > player.rect.w / 2 for p in level.particles.items)
    level.retry()
    assert not level.particles.items and not level.particles.dust_timer.active
    pygame.quit()


def test_sword_impact_emits_once_per_damaging_swing_and_not_for_invulnerable_enemy():
    game = Game()
    level = LevelScene(game, "level1")
    player = level.player
    player.on_ground = True
    player._try_attack()
    guard = MissingGuard(player.rect.right + 2, player.rect.y, {})
    level.enemies = [guard]
    level._combat(0)
    assert len(level.particles.items) == 4
    level._combat(0)
    assert len(level.particles.items) == 4
    level.particles.items.clear()
    guard.INVULNERABLE = True
    player.hit_ids.clear()
    level._combat(0)
    assert not level.particles.items
    pygame.quit()


def test_desktop_restart_clears_movement_particles_and_cooldown():
    game = Game()
    desktop = DesktopScene(game)
    player = desktop.player
    player.on_ground = True
    player.state = type(player.state).RUN
    desktop.particles.movement_feedback(player, True, 0, .016, False)
    assert desktop.particles.items and desktop.particles.dust_timer.active
    desktop.restart()
    assert not desktop.particles.items and not desktop.particles.dust_timer.active
    pygame.quit()
