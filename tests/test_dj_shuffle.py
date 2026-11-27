import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._11_spotify.escena import SpotifyScene
from niveles._11_spotify.arte.dj_shuffle_art import DJShuffleArt


def start():
    game=Game();game.save['flags']=['desktop_intro','recycle_done']+[f'spotify_track_{i}' for i in range(3)]
    level=SpotifyScene(game);game.scenes.push(level);return game,level,level.bosses[0]


def at(boss,level,beat):
    boss.clock=(boss.start_beat+beat)*boss.BEAT;boss.update(0,level.player,level.tilemap)


def test_warning_attack_opening_and_one_pause_per_bar():
    game,level,boss=start();boss.activate();player=level.player
    player.rect.midbottom=boss.pad.midbottom;player.on_ground=True
    for beat,state in ((0,'warn'),(1,'warn'),(2,'attack')):
        at(boss,level,beat);assert boss.state==state and not boss.try_pause(player)
    at(boss,level,3.1);assert boss.pause_open and boss.try_pause(player) and boss.hp==3
    assert not boss.try_pause(player)
    at(boss,level,3.2);assert boss.state=='stagger'
    at(boss,level,7.4);assert not boss.pause_open
    at(boss,level,7.1);player.on_ground=False;assert not boss.try_pause(player)
    player.on_ground=True;player.rect.x=boss.pad.right+100;assert not boss.try_pause(player)
    player.rect.midbottom=boss.pad.midbottom;player.hp=0;assert not boss.try_pause(player)
    boss.take_hit(99);assert boss.hp==3
    pygame.quit()


def test_arena_grants_warning_grace_and_patterns_match_announced_zones():
    game,level,boss=start();level.player.rect.midbottom=(boss.pad.centerx-80,224);level.player.pos.update(level.player.rect.topleft)
    boss.clock=1.2;assert level._arena(introductions_only=True)
    game.scenes.top._finish();assert boss.active
    at(boss,level,-.1);assert boss.state=='idle'
    for bar in range(4):
        at(boss,level,bar*4);warn=boss.zones()
        at(boss,level,bar*4+2);assert boss.zones()==warn and boss.state=='attack'
    boss.hp=2;at(boss,level,12);assert len(boss.zones())==2
    pygame.quit()


def test_old_slice_save_keeps_dj_pending_and_full_completion_skips_rematch():
    game,level,boss=start();game.save['flags'].append('spotify_route_done')
    reloaded=SpotifyScene(game);assert reloaded.word_done and len(reloaded.bosses)==1
    boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
    assert level.exit_open and save.load()['level']=='desktop' and 'spotify_done' in save.load()['flags']
    assert not SpotifyScene(game).bosses
    pygame.quit()


def test_arena_waits_for_tracks_and_real_arrival():
    game=Game();level=SpotifyScene(game);game.scenes.push(level);boss=level.bosses[0]
    level.player.rect.midbottom=boss.pad.midbottom;level._arena();assert not boss.active
    level.word_done=True;level.player.rect.x=40;level._arena();assert not boss.active
    level.player.rect.midbottom=boss.pad.midbottom;boss.clock=level.time
    assert level._arena(introductions_only=True);game.scenes.top._finish();assert boss.active
    pygame.quit()


@pytest.mark.parametrize('reduced',[False,True])
def test_native_poses_and_pause_leave_world_clock_unchanged(reduced):
    game,level,boss=start();game.save['options']['reduce_effects']=reduced
    art=DJShuffleArt(game.assets);assert len(art.frames)==6 and min(f.get_height() for f in art.frames)>300
    boss.activate();level.player.rect.midbottom=boss.pad.midbottom;level.player.pos.update(level.player.rect.topleft)
    level.camera.bounds=level.camera_locks[0];level.camera.update(level.player.rect,0,snap=True)
    before=(boss.hp,boss.rect.copy(),level.time)
    for beat in (0,4,8,2,3):
        at(boss,level,beat);assert level.draw_presentation(game.presentation)
    open_frame=pygame.image.tobytes(game.presentation,'RGB')
    at(boss,level,3.5);level.draw_presentation(game.presentation)
    assert pygame.image.tobytes(game.presentation,'RGB')!=open_frame
    assert before==(boss.hp,boss.rect,level.time)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(.01);clock=boss.clock
    game.input.update([]);game.scenes.update(5);assert boss.clock==clock
    pygame.quit()
