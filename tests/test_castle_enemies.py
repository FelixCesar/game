import pygame

import settings as s
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._02_castillo.enemigos.missing_guard import MissingGuard
from niveles._02_castillo.enemigos.torch import Torch
from niveles._02_castillo.arte.castle_enemies import CastleEnemiesArt


def test_guard_warning_precedes_detection_without_starting_charge():
    game = Game()
    level = LevelScene(game, "level2")
    guard = MissingGuard(200, 100, {})
    level.player.rect.midbottom = (guard.rect.centerx - s.GUARDIA_VISION - 16, guard.rect.bottom)
    assert CastleEnemiesArt.warning(guard, level.player)
    assert not guard.charge.active
    guard.rest.start(.5)
    assert not CastleEnemiesArt.warning(guard, level.player)
    guard.rest.remaining = .1
    assert CastleEnemiesArt.warning(guard, level.player)
    level.player.rect.y -= 40
    assert not CastleEnemiesArt.warning(guard, level.player)
    pygame.quit()


def test_native_enemy_frames_preserve_physics_and_torch_invulnerability():
    game = Game()
    level = LevelScene(game, "level2")
    art = CastleEnemiesArt(game.assets)
    assert len({pygame.image.tobytes(frame, "RGBA") for frame in art.frames}) == 6
    for enemy in (MissingGuard(200, 100, {}), Torch(230, 100, {})):
        before = enemy.rect.copy(), enemy.hp
        surface = pygame.Surface((1440, 810), pygame.SRCALPHA)
        art.draw(surface, enemy, level.player, (0, 0), 6, True)
        assert surface.get_bounding_rect().w > 0
        assert (enemy.rect, enemy.hp) == before
    torch = Torch(20, 20, {})
    hp = torch.hp
    torch.take_hit(1)
    assert torch.hp == hp and torch.alive
    frames = []
    for time in (0, .2):
        torch.time = time
        surface = pygame.Surface((240, 135), pygame.SRCALPHA)
        art.draw(surface, torch, level.player, (0, 0), 2, True)
        frames.append(pygame.image.tobytes(surface, "RGBA"))
    assert frames[0] == frames[1]
    pygame.quit()
