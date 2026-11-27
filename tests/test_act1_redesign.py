import pygame
import pytest
from general.core.game import Game
from general.scenes.levels import open_level


def start(game, level_id):
    game.save['flags'] += [f'{level_id}_entry_cinematic', f'{level_id}_intro']
    game.save['glitches'] = ['clip']
    level = open_level(game,level_id)
    game.scenes.replace(level)
    return level


def test_dungeon_and_backstage_have_different_routes_and_objectives():
    game = Game()
    try:
        dungeon = start(game,'missing')
        workshop = start(game,'sandbox')
        assert len(dungeon.nodes) == 3
        assert not workshop.nodes
        assert dungeon.tilemap.width != workshop.tilemap.width
        assert any(type(e).__name__ == 'SealWarden' for e in dungeon.enemies)
        assert any(type(e).__name__ == 'EraserDrone' for e in workshop.enemies)
        assert workshop.bounce_pads and not workshop.word_done
    finally:
        pygame.quit()


def test_backstage_crumble_warns_then_removes_support_and_retry_restores_it():
    game = Game()
    try:
        level = start(game,'sandbox')
        cell = next(iter(level.fragile_cells))
        layer,row,col = cell
        level.mark_crumble(cell)
        assert level.tilemap.layers[layer][row][col]
        level.advance_collapse(level.CRUMBLE_DELAY+.01)
        assert not level.tilemap.layers[layer][row][col]
        level.retry()
        assert level.tilemap.layers[layer][row][col] and not level.crumbling
    finally:
        pygame.quit()


def test_warden_targets_echo_and_drone_has_telegraphed_dive():
    from niveles._03_mazmorra.enemigos.seal_warden import SealWarden
    from niveles._04_bastidores.enemigos.eraser_drone import EraserDrone
    from general.entities.entity import Entity
    game = Game()
    try:
        dungeon = start(game,'missing')
        player = Entity(400,274,10,14)
        warden = SealWarden(450,260,{})
        warden.decoy = pygame.Rect(420,274,10,14)
        warden.update(.01,player,dungeon.tilemap)
        assert warden.state == 'warn' and warden.target.centerx == warden.decoy.centerx
        drone = EraserDrone(420,180,{})
        drone.update(.01,player,dungeon.tilemap)
        assert drone.state == 'warn' and drone.damage == 0
        drone.update(drone.WARN_TIME,player,dungeon.tilemap)
        assert drone.state == 'dive' and drone.damage == 1
    finally:
        pygame.quit()


def test_void_stays_visible_behind_progress_and_cannot_advance_during_pause():
    from general.scenes.pause_scene import PauseScene
    game = Game()
    try:
        level = start(game,'sandbox')
        level.player.rect.topleft = (1000,274)
        level.player.pos.update(level.player.rect.topleft)
        level.update(1/60)
        assert level.player.rect.x-level.void_front<=240
        before = level.void_front
        game.scenes.push(PauseScene(game,level))
        level.update(1)
        assert level.void_front==before
    finally:
        pygame.quit()


def test_fall_resets_void_to_checkpoint_without_a_second_hit():
    game = Game()
    try:
        level = start(game,'sandbox')
        level.player.spawn.update(816,274)
        level.player.rect.topleft = (1300,340)
        level.player.pos.update(level.player.rect.topleft)
        level.void_front = 1250
        level.update(1/60)
        assert level.player.hp == 4
        assert level.void_front<level.player.rect.x
    finally:
        pygame.quit()
