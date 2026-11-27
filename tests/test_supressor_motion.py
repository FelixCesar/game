import pygame
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.jefes.supressor import Supressor
from niveles._06_bloc.arte.notepad_finish_art import NotepadFinishArt


def test_boss_takes_real_steps_inside_patrol_limits():
    game=Game();level=LevelScene(game,'notepad');boss=level.bosses[0]
    boss.armed=True;boss.activate();boss.facing=-1
    level.player.rect.centerx=80
    before=boss.rect.x
    boss.update(.25,level.player,level.tilemap)
    assert boss.rect.x<before and boss.moving and boss.walk_time>0
    assert boss.patrol_min<=boss.rect.x<=boss.patrol_max
    for _ in range(12):
        boss.update(1/60,level.player,level.tilemap)
        assert boss.moving
    pygame.quit()


def test_attack_keeps_facing_and_ground_support_when_player_crosses():
    game=Game();level=LevelScene(game,'notepad');boss=level.bosses[0]
    boss.armed=True;boss.activate();boss.state='warn';boss.state_age=0;boss.timer.start(.85);boss.facing=-1
    level.player.rect.centerx=450;before=boss.rect.copy()
    boss.update(.2,level.player,level.tilemap)
    assert boss.facing==-1 and boss.rect==before and not boss.moving
    pygame.quit()


def test_attack_contact_and_projectile_match_impact_once():
    game=Game();level=LevelScene(game,'notepad');boss=level.bosses[0]
    boss.armed=True;boss.activate();boss.state='attack';boss.state_age=0;boss.timer.start(.36);boss.attack_fired=False
    assert boss.attack_rect() is None
    boss.update(.18,level.player,level.tilemap)
    assert boss.attack_rect() is not None and len(boss.spawned)==1
    boss.update(.1,level.player,level.tilemap)
    assert len(boss.spawned)==1
    boss.update(.1,level.player,level.tilemap)
    assert boss.state=='recover' and boss.attack_rect() is None
    pygame.quit()


def test_twenty_poses_render_without_changing_boss_geometry():
    game=Game();level=LevelScene(game,'notepad');boss=level.bosses[0]
    art=NotepadFinishArt(game.assets)
    assert len(art.walk)==8 and len(art.boss)==12
    before=boss.rect.copy()
    for state,time in (('idle',.3),('warn',.6),('attack',.2),('recover',.4),('hurt',.1)):
        boss.state=state;boss.state_age=time
        art.draw_boss(game.presentation,boss,(0,0),3)
    assert boss.rect==before
    pygame.quit()
