import pygame
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.enemigos.loose_letter import LooseLetter
from niveles._06_bloc.jefes.supressor import Supressor
from niveles._06_bloc.arte.letter_art import LetterArt


def strike(level,key):
    level.player.hit_ids.clear();level.player.sword_rect=lambda:key.rect.copy();level._puzzles();del level.player.sword_rect


def test_supressor_blocks_last_letter_until_defeated():
    game=Game();level=LevelScene(game,'notepad');game.scenes.push(level)
    boss=level.bosses[0]
    assert isinstance(boss,Supressor)
    for key in level.letter_keys[:-1]:strike(level,key)
    strike(level,level.letter_keys[-1])
    assert level.next_letter==6 and not level.word_done and boss.armed
    from niveles._06_bloc.jefes.supressor import InkBolt
    bolt=InkBolt((300,280),(-1,0));level.enemies.append(bolt)
    boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
    assert bolt not in level.enemies
    strike(level,level.letter_keys[-1])
    assert level.word_done and 'notepad_done' in game.save['flags']
    pygame.quit()


def test_supressor_cannot_be_rushed_outside_recovery():
    boss=Supressor(350,256,{})
    assert not boss.can_be_hit(None)
    boss.state='recover';boss.armed=True
    assert boss.can_be_hit(None)
    boss.take_hit(1)
    assert boss.hp==3


def test_landing_pose_uses_actual_floor_contact():
    from general.world.tilemap import Tilemap
    layers={'solid':[[None]*10 for _ in range(5)]+[[True]*10]}
    tilemap=Tilemap(10,6,layers)
    enemy=LooseLetter(50,40,{})
    enemy.vel.y=100
    for _ in range(60):
        enemy.update(1/120,type('Player',(),{'rect':pygame.Rect(80,60,10,14)})(),tilemap)
        if enemy.landing.active:break
    assert enemy.on_ground and enemy.landing.active
    assert LetterArt.pose(enemy)==7
    assert enemy.rect.bottom==80


def test_letter_does_not_jump_at_midair_apex():
    from general.world.tilemap import Tilemap
    enemy=LooseLetter(30,20,{})
    enemy.hop.stop();enemy.vel.y=0;enemy.on_ground=False
    enemy.update(1/60,type('Player',(),{'rect':pygame.Rect(90,90,10,14)})(),Tilemap(10,10,{}))
    assert enemy.vel.y>0


def test_letter_cannot_land_on_platform_from_below():
    from general.world.tilemap import Tilemap
    grid=[[None]*10 for _ in range(8)];grid[4][3]=True
    enemy=LooseLetter(50,60,{});enemy.vel.y=20
    enemy.update(1/60,type('Player',(),{'rect':pygame.Rect(80,80,10,14)})(),Tilemap(10,8,{'platforms':grid}))
    assert enemy.rect.bottom>64 and not enemy.on_ground


def test_dormant_supressor_does_not_hurt_or_push_player():
    game=Game();level=LevelScene(game,'notepad');game.scenes.push(level)
    boss=level.bosses[0];level.player.rect.center=boss.rect.center;level.player.pos.update(level.player.rect.topleft)
    before=level.player.hp,level.player.vel.copy()
    level._combat(1/60)
    assert (level.player.hp,level.player.vel)==before
    pygame.quit()


def test_supressor_summons_once_falls_and_lands_before_combat():
    game=Game();level=LevelScene(game,'notepad');boss=level.bosses[0]
    ground=boss.rect.copy()
    assert not boss.armed
    for key in level.letter_keys:strike(level,key)
    assert boss.state=='arrival' and boss.rect.bottom<0 and boss.damage==0
    y=boss.pos.y
    strike(level,level.letter_keys[-1])
    assert boss.pos.y==y
    for _ in range(120):
        boss.update(1/60,level.player,level.tilemap)
        if boss.state=='land':break
        assert boss.damage==0 and not boss.can_be_hit(level.player)
    assert boss.state=='land' and boss.rect==ground and boss.pos.y==ground.y
    for _ in range(30):boss.update(1/60,level.player,level.tilemap)
    assert boss.state in ('idle','turn') and boss.damage==1
    pygame.quit()


def test_supressor_has_no_visible_sprite_before_summoning():
    from niveles._06_bloc.arte.notepad_finish_art import NotepadFinishArt
    game=Game();level=LevelScene(game,'notepad');boss=level.bosses[0]
    image=pygame.Surface((480,320),pygame.SRCALPHA)
    boss.draw(image,(0,0))
    NotepadFinishArt(game.assets).draw_boss(image,boss,(0,0),1)
    assert image.get_bounding_rect().w==0
    pygame.quit()
