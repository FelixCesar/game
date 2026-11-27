import pygame

from general.core.game import Game
from niveles._02_castillo.arte.guardian_art import GuardianArt
from tests.test_act1 import guardian_on_flat
import settings as s
from general.scenes.level_scene import LevelScene


def test_guardian_poses_follow_real_windup_and_damage_timers():
    game = Game()
    art = GuardianArt(game.assets)
    boss, player, tilemap = guardian_on_flat()
    seen = set()
    for tick in range(180):
        boss.update(1 / 60, player, tilemap)
        pose = art.pose(boss, player, tick / 60)
        if boss.windup.active:
            assert pose == 2 and boss.attack_rect() is None
            seen.add('warning')
        if boss.slash.active:
            assert pose == 3 and boss.attack_rect() is not None
            seen.add('slash')
        before = boss.rect.copy(), boss.hp, boss.windup.remaining, boss.slash.remaining
        art.draw(game.presentation, boss, player, (0, 100), 3, tick / 60, True)
        assert (boss.rect, boss.hp, boss.windup.remaining, boss.slash.remaining) == before
    assert seen == {'warning', 'slash'}
    assert len({pygame.image.tobytes(frame[0], 'RGBA') for frame in art.frames}) == 8
    pygame.quit()


def test_warning_is_stable_and_slash_effect_uses_real_area():
    game = Game()
    art = GuardianArt(game.assets)
    boss, player, _ = guardian_on_flat()
    for facing in (-1, 1):
        boss.facing = facing
        frames = []
        for remaining in (.39, .34):
            boss.windup.remaining = remaining
            surface = pygame.Surface((480, 270), pygame.SRCALPHA)
            art.draw(surface, boss, player, (0, 0), 1, 0, True)
            frames.append(pygame.image.tobytes(surface, 'RGBA'))
        assert frames[0] == frames[1]
        boss.windup.stop()
        before = pygame.Surface((480, 270), pygame.SRCALPHA)
        boss.slash.start()
        area = boss.attack_rect()
        assert area.w == 20 and area.h == 14
        assert area.left == boss.rect.right if facing > 0 else area.right == boss.rect.left
        art.draw(before, boss, player, (0, 0), 1, 0, True)
        assert art.pose(boss, player, 0) == 3
        boss.slash.stop()
    pygame.quit()


def test_phase_two_jump_poses_follow_real_vertical_velocity():
    boss, player, tilemap = guardian_on_flat()
    boss.hp = s.GUARDIAN_FASE2_VIDA
    player.rect.x = 0
    seen = set()
    for _ in range(90):
        boss.update(1 / 60, player, tilemap)
        if boss.vel.y:
            pose = GuardianArt.pose(boss, player, 0)
            assert pose == (4 if boss.vel.y < 0 else 5)
            seen.add(pose)
    assert boss.jumped and seen == {4, 5}


def test_phase_two_shield_is_static_when_reduced_and_clip_bypasses_block():
    game = Game()
    level = LevelScene(game, 'level2')
    boss = level.bosses[0]
    boss.hp = s.GUARDIAN_FASE2_VIDA
    boss.active = boss.shield_up = True
    level.player.rect.center = boss.rect.center
    shield = boss.blocker()
    level._block(shield)
    assert not shield.colliderect(level.player.rect)
    assert not boss.can_be_hit(level.player)
    level.player.clipping = True
    level.player.rect.center = boss.rect.center
    before = level.player.rect.copy()
    level._block(shield)
    assert level.player.rect == before and boss.can_be_hit(level.player)
    art = GuardianArt(game.assets)
    frames = []
    for time in (0, .3):
        surface = pygame.Surface((480, 270), pygame.SRCALPHA)
        art.draw(surface, boss, level.player, (boss.rect.x - 200, 0), 1, time, True)
        frames.append(pygame.image.tobytes(surface, 'RGBA'))
    assert frames[0] == frames[1] and boss.blocker() == shield
    pygame.quit()


def test_guardian_defeat_is_visual_only_expires_and_resets():
    game = Game()
    level = LevelScene(game, 'level2')
    boss = level.bosses[0]
    boss.take_hit(boss.hp)
    level._on_enemy_killed(boss)
    level.enemies = []
    assert not level.bosses and len(level.guardian_defeats) == 1
    art = GuardianArt(game.assets)
    frames = []
    for remaining in (.5, .1):
        surface = pygame.Surface((480, 270), pygame.SRCALPHA)
        art.draw_defeat(surface, boss.rect, remaining, 1, (boss.rect.x - 200, 0), 1)
        frames.append(pygame.image.tobytes(surface, 'RGBA'))
    assert frames[0] != frames[1]
    level.update(s.GUARDIAN_DERROTA_TIEMPO + .01)
    assert not level.guardian_defeats
    level.guardian_defeats.append((boss.rect, .3, 1))
    level.retry()
    assert not level.guardian_defeats and level.bosses
    pygame.quit()
