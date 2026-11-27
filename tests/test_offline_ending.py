import pygame
import pytest
from general.core.game import Game
from general.core import save
from niveles._07_chrome.escena import OfflineScene
from niveles._07_chrome.cinematicas.offline_ending_scene import OfflineEndingScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
@pytest.mark.parametrize('skip',(False,True))
def test_reconnection_freezes_level_and_returns_to_unlocked_desktop(character,reduced,skip):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    game.save['flags']=['desktop_intro'];level=OfflineScene(game);game.scenes.push(level)
    boss=level.bosses[0];level._on_enemy_killed(boss)
    scene=game.scenes.top
    assert isinstance(scene,OfflineEndingScene)
    before=(level.player.rect.copy(),level.player.hp,level.run_time)
    game.audio.enabled=False
    for time in (0,1.7,3.5,5.5,7.4,8.5,10.5):
        scene.time=time;assert scene.draw_presentation(game.presentation)
    scene.time=0
    if skip:game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(.1 if skip else scene.EXIT_DURATION)
    assert isinstance(game.scenes.top,DesktopScene)
    assert not game.scenes.top._locked(next(icon for icon in game.scenes.top.icons if icon.key=='word'))
    assert (level.player.rect,level.player.hp,level.run_time)==before
    assert game.save['character']==character and game.save['level']=='desktop'
    assert game.save['flags'].count('offline_done')==1
    assert game.save['flags'].count(scene.EXIT_FLAG)==1
    assert not scene.channels
    assert save.load()['level']=='desktop' and 'offline_done' in save.load()['flags']
    pygame.quit()


def test_reconnection_cues_fire_once_on_large_tick(monkeypatch):
    game=Game();game.save['flags']=['desktop_intro'];level=OfflineScene(game);game.scenes.push(level)
    level._on_enemy_killed(level.bosses[0]);scene=game.scenes.top
    played=[];monkeypatch.setattr(scene,'_play',played.append)
    scene.update(scene.EXIT_DURATION-.1);scene.update(0)
    assert played==[name for _,name in scene.EXIT_CUES]
    scene._finish();pygame.quit()


@pytest.mark.parametrize('at',(1.2,3.5,6.5,8.5))
def test_skip_in_each_shot_releases_audio_channels(at):
    game=Game();game.save['flags']=['desktop_intro'];level=OfflineScene(game);game.scenes.push(level)
    level._on_enemy_killed(level.bosses[0]);scene=game.scenes.top
    scene.update(at);channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert isinstance(game.scenes.top,DesktopScene) and not scene.channels
    assert all(not channel.get_busy() and channel.get_volume()==1 for channel in channels)
    pygame.quit()
