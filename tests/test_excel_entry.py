import pygame
import pytest
from general.core.game import Game
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.cinematicas.excel_entry_scene import ExcelEntryScene
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.levels import open_level


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
@pytest.mark.parametrize('skip',(False,True))
def test_first_excel_entry_is_opaque_freezes_world_and_keeps_character(character,reduced,skip):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    game.save['flags']=['desktop_intro','word_done'];hub=DesktopScene(game);game.scenes.push(hub)
    hub._open(next(i for i in hub.icons if i.key=='excel'))
    scene=game.scenes.top;assert isinstance(scene,ExcelEntryScene)
    level=scene.level
    before=(level.player.rect.copy(),level.player.hp,level.time,[p.time for p in level.pages])
    game.audio.enabled=False
    for time in (0,2.5,4,5.5,8.2,9.9):
        scene.time=time;assert scene.draw_presentation(game.presentation)
        if time==0:assert pygame.image.tobytes(game.presentation,'RGB')!=pygame.image.tobytes(scene.frozen,'RGB')
    scene.time=0
    if skip:game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(.1 if skip else scene.duration)
    assert game.scenes.top is level and game.save['character']==character
    assert before==(level.player.rect,level.player.hp,level.time,[p.time for p in level.pages])
    assert game.save['flags'].count(scene.ENTRY_FLAG)==1 and not scene.channels
    game.input.update([]);game.scenes.replace(hub)
    hub._open(next(i for i in hub.icons if i.key=='excel'))
    assert isinstance(game.scenes.top,ExcelScene)
    assert isinstance(open_level(game,'excel'),ExcelScene)
    pygame.quit()


@pytest.mark.parametrize('at',(1,3.6,6.5,8.9))
def test_skip_each_excel_shot_releases_audio(at):
    game=Game();level=ExcelScene(game);game.scenes.push(level)
    scene=ExcelEntryScene(game,level);game.scenes.push(scene);scene.update(at)
    channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert game.scenes.top is level and not scene.channels
    assert all(not channel.get_busy() and channel.get_volume()==1 for channel in channels)
    pygame.quit()


def test_excel_cues_cross_once_and_reduced_action_is_stable(monkeypatch):
    game=Game();level=ExcelScene(game);game.scenes.push(level)
    scene=ExcelEntryScene(game,level);game.scenes.push(scene)
    played=[];monkeypatch.setattr(scene,'_play',played.append)
    scene.update(scene.duration-.1);scene.update(0)
    assert played==[name for _,name in scene.ENTRY_CUES]
    game.save['options']['reduce_effects']=True;images=[]
    for time in (6.2,6.3):
        scene.time=time;scene.draw_presentation(game.presentation)
        images.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert images[0]==images[1]
    scene._finish();pygame.quit()



def test_cursor_does_not_cover_formula_operands():
    game=Game();scene=ExcelEntryScene(game,ExcelScene(game));scene.time=6.2
    rect=scene._guide_cursor(game.presentation)
    scale=game.presentation.get_width()/480
    for index in range(3):
        cell=pygame.Rect(round((115+index*92)*scale),round(82*scale),round(66*scale),round(38*scale))
        assert not rect.colliderect(cell)
    assert game.presentation.get_rect().contains(rect)
    pygame.quit()
