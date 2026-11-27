import pygame
import pytest
from general.core.game import Game
from niveles._11_spotify.escena import SpotifyScene


def start(reduced=False):
    game=Game();game.save['flags']=['desktop_intro','recycle_done'];game.save['options']['reduce_effects']=reduced
    level=SpotifyScene(game);game.scenes.push(level);return game,level


def test_final_crossings_have_safe_checkpoints_and_end_before_boss_arena():
    game,level=start()
    final_pages=level.pages[3:]
    assert len(final_pages)==3
    for page in final_pages:
        checkpoint=max((cp for cp in level.checkpoints if cp.rect.right<page.rect.left),
                       key=lambda cp:cp.rect.x)
        ground=pygame.Rect(checkpoint.rect.centerx,224,1,1)
        assert level.tilemap.solids_in(ground)
        assert not any(rect.colliderect(checkpoint.rect) for rect in level.equalizers)
        assert 0<page.rect.left-checkpoint.rect.right<400
    arena=level.camera_locks[0]
    assert max(page.rect.right for page in level.pages)<arena.left
    assert arena.contains(level.bosses[0].rect) and arena.contains(level.exits[0].rect)
    pygame.quit()


@pytest.mark.parametrize('index',range(6))
def test_rider_stays_supported_over_four_beat_cycle(index):
    game,level=start();page=level.pages[index]
    assert page.period==4*level.BEAT and page.axis=='y'
    level.player.rect.midbottom=(page.rect.centerx,page.rect.top)
    level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
    origin=page.rect.copy();game.input.update([])
    for _ in range(300):
        game.scenes.update(1/120)
        assert level.player.rect.bottom==page.rect.top and level.player.on_ground
        assert level.player.hp==5
    assert page.rect==origin and abs(level.time-4*level.BEAT)<1e-8
    pygame.quit()


def test_jump_detaches_and_pause_freezes_platforms_and_clock():
    game,level=start();page=level.pages[0]
    level.player.rect.midbottom=(page.rect.centerx,page.rect.top);level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground=True
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_SPACE)])
    game.scenes.update(1/60)
    assert level.player.vel.y<0 and level.player.rect.bottom<page.rect.top
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    before=(level.time,[p.rect.copy() for p in level.pages]);game.scenes.update(1/60)
    game.input.update([]);game.scenes.update(5)
    assert before==(level.time,[p.rect for p in level.pages])
    pygame.quit()


def test_reduced_effects_preserve_identical_gameplay_motion_and_render_does_not_move_platforms():
    trajectories=[]
    for reduced in (False,True):
        game,level=start(reduced);game.input.update([]);positions=[]
        for _ in range(90):
            game.scenes.update(1/60);positions.append(tuple(p.rect.y for p in level.pages))
        before=[p.rect.copy() for p in level.pages]
        level.draw_presentation(game.presentation);level.draw(game.surface)
        assert before==[p.rect for p in level.pages]
        trajectories.append(positions);level.retry()
        assert level.time==0 and all(p.time==0 for p in level.pages)
        pygame.quit()
    assert trajectories[0]==trajectories[1]


def test_ignored_pause_during_death_does_not_desynchronize_bridges():
    game,level=start();level.player.hp=0
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(1/60)
    assert level.time>0 and all(abs(p.time-level.time)<1e-8 for p in level.pages)
    pygame.quit()
