import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._11_spotify.escena import SpotifyScene
from niveles._11_spotify.cinematicas.spotify_ending_scene import SpotifyEndingScene
from niveles._05_escritorio.escena import DesktopScene


@pytest.mark.parametrize('exiting',[False,True])
@pytest.mark.parametrize('reduced',[False,True])
@pytest.mark.parametrize('character',['hombre','mujer'])
def test_closing_keeps_geometry_and_returns_to_exact_destination(exiting,reduced,character):
    game=Game();game.save['flags']=['desktop_intro','spotify_done'];game.save['character']=character
    game.save['options']['reduce_effects']=reduced
    level=SpotifyScene(game);game.scenes.push(level);scene=SpotifyEndingScene(game,level,exiting=exiting)
    game.scenes.push(scene);before=(level.time,level.player.rect.copy(),[p.rect.copy() for p in level.pages])
    images=[]
    for t in (.5,2.6,4.3,6):
        scene.time=t;scene.draw_presentation(game.presentation);images.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert len(set(images))>=3 and before==(level.time,level.player.rect,[p.rect for p in level.pages])
    scene._finish();scene._finish()
    assert game.scenes.top is (scene.desktop if exiting else level)
    assert save.load()['flags'].count(scene.flag)==1
    if exiting:assert save.load()['level']=='desktop'
    pygame.quit()


def test_final_pause_saves_win_freezes_clock_and_still_requires_walking_to_exit():
    game=Game();game.save['flags']=['desktop_intro','spotify_dj_intro']+[f'spotify_track_{i}' for i in range(3)]
    level=SpotifyScene(game);game.scenes.push(level);boss=level.bosses[0]
    boss.activate();boss.hp=1;level.time=3.1*boss.BEAT
    level.player.rect.midbottom=boss.pad.midbottom;level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)]);level.update(.01)
    scene=game.scenes.top;assert isinstance(scene,SpotifyEndingScene) and not scene.exiting
    assert level.exit_open and 'spotify_done' in save.load()['flags'] and save.load()['level']=='desktop'
    assert all(abs(p.time-level.time%p.period)<1e-8 for p in level.pages)
    before=(level.time,[p.rect.copy() for p in level.pages])
    level._go('desktop');assert game.scenes.top is scene
    game.input.update([]);scene.update(scene.duration)
    assert game.scenes.top is level and before==(level.time,[p.rect for p in level.pages])
    level._go('desktop');scene=game.scenes.top
    assert scene.exiting
    scene.update(scene.duration);assert game.scenes.top is scene.desktop and isinstance(scene.desktop,DesktopScene)
    pygame.quit()


@pytest.mark.parametrize('exiting',[False,True])
@pytest.mark.parametrize('at',[.5,3,6])
def test_skip_audio_cleanup_and_saved_progress(exiting,at,monkeypatch):
    game=Game();game.save['flags']=['desktop_intro','spotify_done'];level=SpotifyScene(game);game.scenes.push(level)
    scene=SpotifyEndingScene(game,level,exiting=exiting);game.scenes.push(scene)
    played=[];original=scene._play
    def play(name):played.append(name);original(name)
    monkeypatch.setattr(scene,'_play',play)
    game.input.update([]);scene.update(at);scene.update(0)
    assert played==[name for t,name in scene.cues if t<=at]
    channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)]);scene.update(.01)
    assert scene.finished and not scene.channels and 'spotify_done' in save.load()['flags']
    assert all(not c.get_busy() and c.get_volume()==1 for c in channels)
    pygame.quit()


@pytest.mark.parametrize('exiting',[False,True])
def test_silent_large_step_finishes_without_physics(exiting):
    game=Game();game.save['flags']=['desktop_intro','spotify_done'];game.audio.enabled=False
    level=SpotifyScene(game);game.scenes.push(level);scene=SpotifyEndingScene(game,level,exiting=exiting)
    game.scenes.push(scene);game.input.update([]);scene.update(scene.duration+1)
    assert scene.finished and level.time==0 and not scene.channels
    pygame.quit()
