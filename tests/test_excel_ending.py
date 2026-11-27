import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.cinematicas.excel_ending_scene import ExcelEndingScene
from niveles._05_escritorio.escena import DesktopScene
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
@pytest.mark.parametrize('exiting',(False,True))
def test_excel_ending_preserves_world_and_skip_destination(character,reduced,exiting):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    game.save['flags']=['desktop_intro','excel_done'];level=ExcelScene(game);game.scenes.push(level)
    boss=level.bosses.pop();boss.hp=0;boss.alive=False
    scene=ExcelEndingScene(game,level,exiting=exiting,boss=boss);game.scenes.push(scene)
    before=(level.player.rect.copy(),level.player.hp,level.time,[p.time for p in level.pages])
    assert sum(scene.repaired_values)==scene.repaired_total
    game.audio.enabled=False
    for time in ((0,1.8,3.2,4.8,6.5) if exiting else (0,1.7,3.2,4.6,5.6,8)):
        scene.time=time;assert scene.draw_presentation(game.presentation)
    assert before==(level.player.rect,level.player.hp,level.time,[p.time for p in level.pages])
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert (game.scenes.top is scene.desktop) if exiting else (game.scenes.top is level)
    assert not scene.channels and save.load()['character']==character
    assert 'excel_done' in save.load()['flags'] and game.save['flags'].count(scene.flag)==1
    if exiting:assert save.load()['level']=='desktop'
    pygame.quit()


def test_excel_defeat_freezes_clears_attacks_and_then_requires_exit():
    game=Game();game.save['flags']=['desktop_intro'];level=ExcelScene(game);game.scenes.push(level)
    boss=level.bosses[0];boss.hp=0;boss.alive=False
    level.enemies.append(CorrectionStamp(100,214,{'once':True}))
    level._on_enemy_killed(boss)
    scene=game.scenes.top;assert isinstance(scene,ExcelEndingScene) and not scene.exiting
    assert save.load()['level']=='desktop' and 'excel_done' in save.load()['flags']
    assert not any(isinstance(e,CorrectionStamp) for e in level.enemies)
    level._go('desktop');assert game.scenes.top is scene
    game.input.update([]);scene.update(scene.duration)
    assert game.scenes.top is level and not level.bosses
    level._go('desktop');scene=game.scenes.top
    assert isinstance(scene,ExcelEndingScene) and scene.exiting
    scene.update(scene.duration)
    assert game.scenes.top is scene.desktop and isinstance(scene.desktop,DesktopScene)
    pygame.quit()


@pytest.mark.parametrize('exiting',(False,True))
def test_excel_ending_audio_cues_once_and_cleaned_when_skipping(exiting,monkeypatch):
    game=Game();game.save['flags']=['desktop_intro','excel_done'];level=ExcelScene(game);game.scenes.push(level)
    scene=ExcelEndingScene(game,level,exiting=exiting,boss=level.bosses[0]);game.scenes.push(scene)
    played=[];original=scene._play
    def play(name):played.append(name);original(name)
    monkeypatch.setattr(scene,'_play',play)
    scene.update(scene.duration-.1);scene.update(0)
    assert played==[name for _,name in scene.cues]
    channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert not scene.channels and all(not c.get_busy() and c.get_volume()==1 for c in channels)
    pygame.quit()


@pytest.mark.parametrize('exiting',(False,True))
@pytest.mark.parametrize('at',(.4,3.4,5.6))
def test_skip_each_excel_ending_shot_releases_channels(exiting,at):
    game=Game();game.save['flags']=['desktop_intro','excel_done'];level=ExcelScene(game);game.scenes.push(level)
    scene=ExcelEndingScene(game,level,exiting=exiting,boss=level.bosses[0]);game.scenes.push(scene)
    scene.update(at);channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert not scene.channels and all(not c.get_busy() and c.get_volume()==1 for c in channels)
    assert game.scenes.top is scene.desktop if exiting else game.scenes.top is level
    pygame.quit()


@pytest.mark.parametrize('exiting',(False,True))
def test_reduced_excel_ending_has_stable_action(exiting):
    game=Game();game.save['options']['reduce_effects']=True;level=ExcelScene(game)
    scene=ExcelEndingScene(game,level,exiting=exiting,boss=level.bosses[0]);frames=[]
    for time in (3.4,3.5):
        scene.time=time;scene.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert frames[0]==frames[1]
    pygame.quit()
