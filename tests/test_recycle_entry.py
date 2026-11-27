import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene
from niveles._10_papelera.escena import RecycleScene
from niveles._10_papelera.cinematicas.recycle_entry_scene import RecycleEntryScene


def enter(game):
    game.save['flags']=['desktop_intro','notepad_done','offline_done','word_done','excel_done']
    hub=DesktopScene(game);game.scenes.push(hub)
    icon=next(i for i in hub.icons if i.key=='recycle_bin')
    hub._open(icon)
    return game.scenes.top,icon


@pytest.mark.parametrize('character',['hombre','mujer'])
@pytest.mark.parametrize('reduced',[False,True])
def test_entry_is_first_visible_scene_and_world_waits(character,reduced):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    scene,icon=enter(game);assert isinstance(scene,RecycleEntryScene)
    level=scene.level;assert isinstance(level,RecycleScene) and scene.icon_rect==icon.rect
    before=(level.player.rect.copy(),level.time,tuple(a.restored for a in level.archives))
    frames=[]
    for t in (.4,1.9,3,5.2,8.2):
        scene.time=t;game.scenes.draw(game.surface,game.presentation)
        frames.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert len(set(frames))==5
    assert before==(level.player.rect,level.time,tuple(a.restored for a in level.archives))
    assert scene.flag not in game.save['flags']
    scene._finish();scene._finish()
    assert game.scenes.top is level and save.load()['flags'].count(scene.flag)==1
    level.restart();assert game.scenes.top is level
    hub=DesktopScene(game);game.scenes.replace(hub);hub._open(icon)
    assert isinstance(game.scenes.top,RecycleScene)
    pygame.quit()


@pytest.mark.parametrize('at',[.5,3,6.4,8.5])
def test_skip_cleans_channels_and_does_not_restore_archives(at,monkeypatch):
    game=Game();scene,_=enter(game);played=[];original=scene._play
    def play(name):played.append(name);original(name)
    monkeypatch.setattr(scene,'_play',play)
    game.input.update([]);scene.update(at);scene.update(0)
    assert played==[name for t,name in scene.cues if t<=at]
    channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)]);scene.update(.01)
    assert game.scenes.top is scene.level and not scene.channels
    assert all(not c.get_busy() and c.get_volume()==1 for c in channels)
    assert not any(a.restored for a in scene.level.archives)
    pygame.quit()


def test_audio_disabled_and_large_timestep_finishes_without_world_tick():
    game=Game();game.audio.enabled=False;scene,_=enter(game)
    before=scene.level.time;game.input.update([]);scene.update(scene.duration+10)
    assert game.scenes.top is scene.level and scene.level.time==before and not scene.channels
    pygame.quit()


@pytest.mark.parametrize('progress',['recycle_restored_0','recycle_done'])
def test_old_progress_does_not_reintroduce_papelera(progress):
    game=Game();game.save['flags']=['desktop_intro','excel_done',progress]
    hub=DesktopScene(game);game.scenes.push(hub)
    hub._open(next(i for i in hub.icons if i.key=='recycle_bin'))
    assert isinstance(game.scenes.top,RecycleScene)
    pygame.quit()
