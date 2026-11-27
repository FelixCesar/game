import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene
from niveles._10_papelera.cinematicas.recycle_ending_scene import RecycleEndingScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize('exiting',[False,True])
@pytest.mark.parametrize('reduced',[False,True])
@pytest.mark.parametrize('character',['hombre','mujer'])
def test_ending_keeps_world_intact_and_hands_control_back(exiting,reduced,character):
    game=Game();game.save['flags']=['desktop_intro','excel_done','recycle_done']
    game.save['character']=character;game.save['options']['reduce_effects']=reduced
    level=RecycleScene(game);game.scenes.push(level)
    scene=RecycleEndingScene(game,level,exiting=exiting);game.scenes.push(scene)
    before=(level.player.rect.copy(),level.player.hp,level.time)
    frames=[]
    for t in (.5,2.2,3.8,6,8 if not exiting else 6.8):
        scene.time=t;scene.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert len(set(frames))>=3 and before==(level.player.rect,level.player.hp,level.time)
    scene._finish();scene._finish()
    assert game.save['flags'].count(scene.flag)==1
    assert game.scenes.top is (scene.desktop if exiting else level)
    if exiting:assert save.load()['level']=='desktop'
    pygame.quit()


def test_last_core_pauses_before_world_can_trigger_exit_and_victory_is_saved():
    game=Game();game.save['flags']=['desktop_intro','excel_done','recycle_boss_intro']
    level=RecycleScene(game);game.scenes.push(level);level.word_done=True
    boss=level.bosses[0];boss.activate();boss.hp=1;boss._enter('recover',3.4)
    level.player.rect.midbottom=(boss.core_rect.centerx,224);level.player.pos.update(level.player.rect.topleft)
    level.player.clipping=True
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)])
    before=level.time;level.update(0)
    assert isinstance(game.scenes.top,RecycleEndingScene) and not game.scenes.top.exiting
    assert level.time==before and not level.bosses and level.exit_open
    assert 'recycle_done' in save.load()['flags'] and save.load()['level']=='desktop'
    scene=game.scenes.top;level._go('desktop');assert game.scenes.top is scene
    scene._finish();level._go('desktop');scene=game.scenes.top
    assert scene.exiting
    scene._finish();assert isinstance(game.scenes.top,DesktopScene)
    pygame.quit()


@pytest.mark.parametrize('exiting',[False,True])
@pytest.mark.parametrize('at',[.5,3.5,6])
def test_skip_cleans_audio_and_keeps_progress(exiting,at,monkeypatch):
    game=Game();game.save['flags']=['desktop_intro','recycle_done'];level=RecycleScene(game);game.scenes.push(level)
    scene=RecycleEndingScene(game,level,exiting=exiting);game.scenes.push(scene)
    played=[];original=scene._play
    def play(name):played.append(name);original(name)
    monkeypatch.setattr(scene,'_play',play)
    game.input.update([]);scene.update(at);scene.update(0)
    assert played==[name for t,name in scene.cues if t<=at]
    channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)]);scene.update(.01)
    assert scene.finished and not scene.channels
    assert all(not c.get_busy() and c.get_volume()==1 for c in channels)
    assert 'recycle_done' in save.load()['flags']
    pygame.quit()
