import pygame
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene
from niveles._10_papelera.jefes.corrupt_file import CorruptFile,FileShard


def test_core_requires_clip_recovery_and_proximity_and_only_one_restore_per_opening():
    game=Game();level=RecycleScene(game);boss=level.bosses[0];boss.activate()
    player=level.player;player.rect.center=boss.core_rect.center
    assert not boss.restore_core(player) and boss.hp==4
    boss.state='recover';boss.timer.start(boss.RECOVERY)
    assert not boss.restore_core(player)
    player.clipping=True;assert boss.restore_core(player) and boss.hp==3
    assert not boss.restore_core(player) and boss.hp==3 and boss.blocker() is None
    boss.state='recover';player.rect.x-=200
    assert not boss.restore_core(player)
    assert not boss.can_be_hit(player)
    boss.take_hit(20);assert boss.hp==3
    pygame.quit()


def test_attack_holds_facing_fires_once_then_exposes_core_and_waits_for_retreat():
    game=Game();level=RecycleScene(game);boss=level.bosses[0];boss.activate()
    boss.state='warn';boss.timer.start(.01);boss.facing=-1
    level.player.rect.x=boss.rect.right+80
    boss.update(.02,level.player,level.tilemap)
    assert boss.state=='attack' and boss.facing==-1 and not boss.spawned
    boss.update(.18,level.player,level.tilemap)
    assert len(boss.spawned)==2 and all(isinstance(e,FileShard) for e in boss.spawned)
    boss.update(.18,level.player,level.tilemap)
    assert boss.state=='recover' and boss.damage==0
    level.player.rect.center=boss.core_rect.center;level.player.clipping=True
    assert boss.restore_core(level.player)
    boss.update(1,level.player,level.tilemap)
    assert boss.state=='stagger' and boss.damage==0
    level.player.rect.x=boss.rect.left-100
    boss.update(.2,level.player,level.tilemap)
    assert boss.state=='idle'
    pygame.quit()


def test_second_phase_announces_second_volley_before_safe_recovery():
    game=Game();level=RecycleScene(game);boss=level.bosses[0];boss.activate();boss.hp=2
    boss._enter('attack',boss.ATTACK);boss.facing=-1
    boss.update(.18,level.player,level.tilemap);assert len(boss.spawned)==3
    boss.update(.18,level.player,level.tilemap)
    assert boss.state=='reload' and boss.timer.remaining>=.69
    level.player.rect.x=boss.rect.right+100
    boss.update(.71,level.player,level.tilemap)
    assert boss.state=='attack' and boss.facing==-1
    boss.update(.18,level.player,level.tilemap);assert len(boss.spawned)==6
    boss.update(.18,level.player,level.tilemap)
    assert boss.state=='recover' and boss.damage==0 and boss.timer.remaining==2.6
    pygame.quit()


def test_completed_archives_activate_boss_and_restore_missing_clip_for_old_saves():
    game=Game();game.save['flags']=['desktop_intro']+[f'recycle_restored_{i}' for i in range(3)]
    game.save['glitches']=[];level=RecycleScene(game);game.scenes.push(level)
    level.player.rect.midbottom=(164*16+20,224);level.player.pos.update(level.player.rect.topleft)
    level._arena()
    from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene
    assert isinstance(game.scenes.top,RecycleBossIntroScene) and 'clip' in game.save['glitches']
    game.scenes.top._finish()
    assert level.bosses[0].active
    assert any(g.name=='clip' for g in level.player.glitches)
    pygame.quit()



def test_native_core_matches_interaction_zone_and_all_poses_keep_geometry():
    from niveles._10_papelera.arte.corrupt_file_art import CorruptFileArt
    game=Game();level=RecycleScene(game);boss=level.bosses[0];art=CorruptFileArt(game.assets)
    assert len(art.frames)==8
    frame=art.frames[4];rgb=pygame.surfarray.array3d(frame)
    mint=(rgb[:,:,1]>160)&(rgb[:,:,2]>130)&(rgb[:,:,0]<140)
    xs,ys=mint.nonzero();assert len(xs)>100
    factor=52/art.reference;px,py=art.feet[4]
    boss.facing=-1
    painted=pygame.Vector2(boss.rect.centerx+(xs.mean()-px)*factor,boss.rect.bottom+(ys.mean()-py)*factor)
    assert painted.distance_to(boss.core_rect.center)<8
    boss.activate();before=(boss.rect.copy(),boss.hp,boss.timer.remaining)
    image=pygame.Surface((1440,810),pygame.SRCALPHA)
    for state in ('idle','warn','attack','recover','stagger'):
        boss.state=state;art.draw(image,boss,(boss.rect.x-200,0),3)
    assert before==(boss.rect,boss.hp,boss.timer.remaining)
    pygame.quit()


def test_boss_warning_sound_is_only_played_on_transition(monkeypatch):
    game=Game();game.save['flags']=[];level=RecycleScene(game);game.scenes.push(level)
    boss=level.bosses[0];boss.activate();boss.timer.stop()
    sounds=[];monkeypatch.setattr(game.audio,'play_sfx',sounds.append)
    game.input.update([]);level.update(.01);level.update(.01)
    assert sounds.count('castle_signal.wav')==1
    pygame.quit()
