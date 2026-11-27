"""Slime elástico con silueta acotada y derrota puramente visual."""

import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._01_pradera.enemigos.slime import Slime
from general.scenes.level_scene import LevelScene
from niveles._01_pradera.arte.pradera_slime import SlimeArt


def test_slime_source_has_six_poses_and_last_is_nearly_gone():
    game = Game()
    art = SlimeArt(game.assets)
    assert len(art.frames) == 6
    assert len({pygame.image.tobytes(image, "RGBA") for image, _, _ in art.frames}) == 6
    assert pygame.mask.from_surface(art.frames[-1][0]).count() < (
        pygame.mask.from_surface(art.frames[0][0]).count() / 10
    )
    pygame.quit()


@pytest.mark.parametrize("scale", (3, 6))
def test_slime_patrol_frames_fit_hitbox_and_render_does_not_move_enemy(scale):
    game = Game()
    art = SlimeArt(game.assets)
    enemy = Slime(20, 30, {}, game.assets)
    before = enemy.rect.copy()
    frames = []
    for time in (0, .2, .4):
        surface = pygame.Surface((400, 300), pygame.SRCALPHA)
        art.draw(surface, enemy, (0, 0), scale, time)
        bounds = pygame.mask.from_surface(surface).get_bounding_rects()
        assert bounds
        visible = bounds[0].unionall(bounds[1:])
        assert visible.w <= (enemy.rect.w + 2) * scale
        assert visible.h <= enemy.rect.h * scale + 2
        assert visible.bottom <= enemy.rect.bottom * scale + 1
        assert enemy.rect == before
        frames.append(pygame.image.tobytes(surface, "RGBA"))
    assert len(set(frames)) == 3
    pygame.quit()


def test_slime_defeat_is_visual_only_expires_and_retry_clears():
    game = Game()
    level = LevelScene(game, "level1")
    player = level.player
    enemy = Slime(player.rect.right + 2, player.rect.bottom - 10, {}, game.assets)
    level.enemies = [enemy]
    player._try_attack()
    level._combat(0)
    assert not enemy.alive and enemy not in level.enemies
    assert len(level.slime_defeats) == 1
    level._combat(0)
    assert len(level.slime_defeats) == 1
    before = player.hp
    player.rect.topleft = enemy.rect.topleft
    player.pos.update(player.rect.topleft)
    level._combat(0)
    assert player.hp == before
    level.update(s.BABA_DERROTA_TIEMPO + .01)
    assert not level.slime_defeats
    level.slime_defeats.append((enemy.rect.copy(), s.BABA_DERROTA_TIEMPO, enemy.facing))
    level.retry()
    assert not level.slime_defeats
    pygame.quit()
