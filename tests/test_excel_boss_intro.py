import pygame
import pytest
from general.core.game import Game
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.cinematicas.excel_boss_intro_scene import ExcelBossIntroScene


def arena(game,level):
    level.player.rect.midbottom=(420,220);level.player.pos.update(level.player.rect.topleft)
    game.input.update([])
    assert level._arena(introductions_only=True)
    return game.scenes.top


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
@pytest.mark.parametrize('skip',(False,True))
def test_ref_intro_stops_world_then_starts_idle_boss_once(character,reduced,skip):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    level=ExcelScene(game);game.scenes.push(level);boss=level.bosses[0]
    scene=arena(game,level);assert isinstance(scene,ExcelBossIntroScene) and not boss.active
    before=(level.player.rect.copy(),level.player.hp,level.time,[p.time for p in level.pages],boss.hp)
    game.audio.enabled=False
    for time in (0,2.2,4.2,6.8,9.5,11.3):
        scene.time=time;assert scene.draw_presentation(game.presentation)
    assert before==(level.player.rect,level.player.hp,level.time,[p.time for p in level.pages],boss.hp)
    scene.time=0
    if skip:game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(.1 if skip else scene.duration)
    assert game.scenes.top is level and boss.active and boss.state=='idle'
    assert not boss.spawned and boss.timer.remaining==boss.IDLE
    assert game.save['flags'].count(scene.ENTRY_FLAG)==1 and not scene.channels
    assert game.save['character']==character
    level._load();level.player.rect.midbottom=(420,220)
    game.input.update([]);assert not level._arena()
    assert game.scenes.top is level and level.bosses[0].active
    pygame.quit()


@pytest.mark.parametrize('at',(1,3.8,6.8,9.5))
def test_skip_each_ref_shot_cleans_channels(at):
    game=Game();level=ExcelScene(game);game.scenes.push(level);scene=arena(game,level)
    scene.update(at);channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert game.scenes.top is level and not scene.channels
    assert all(not channel.get_busy() and channel.get_volume()==1 for channel in channels)
    pygame.quit()


def test_ref_signals_cross_once_and_reduced_pose_is_stable(monkeypatch):
    game=Game();level=ExcelScene(game);game.scenes.push(level);scene=arena(game,level)
    played=[];monkeypatch.setattr(scene,'_play',played.append)
    scene.update(scene.duration-.1);scene.update(0)
    assert played==[name for _,name in scene.ENTRY_CUES]
    game.save['options']['reduce_effects']=True;frames=[]
    for time in (4.3,4.4):
        scene.time=time;scene.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert frames[0]==frames[1]
    scene._finish();pygame.quit()



def test_arena_crossed_during_physics_stops_at_cinematic_push(monkeypatch):
    game=Game();level=ExcelScene(game);game.scenes.push(level)
    level.player.rect.midbottom=(420,226);level.player.pos.update(level.player.rect.topleft)
    level.player.vel.y=-160;level.player.on_ground=False
    snapshots=[];push=game.scenes.push
    def capture(scene):
        snapshots.append((level.time,[p.time for p in level.pages]))
        push(scene)
    monkeypatch.setattr(game.scenes,'push',capture)
    game.input.update([]);level.update(1/60)
    assert isinstance(game.scenes.top,ExcelBossIntroScene)
    assert (level.time,[p.time for p in level.pages])==snapshots[-1]
    pygame.quit()
