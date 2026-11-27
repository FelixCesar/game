import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._11_spotify.escena import SpotifyScene
from niveles._11_spotify.cinematicas.spotify_boss_intro_scene import SpotifyBossIntroScene


def start(character='hombre',reduced=False):
    game=Game();game.save['flags']=['desktop_intro','recycle_done']+[f'spotify_track_{i}' for i in range(3)]
    game.save['character']=character;game.save['options']['reduce_effects']=reduced
    level=SpotifyScene(game);game.scenes.push(level);boss=level.bosses[0]
    level.player.rect.midbottom=(boss.pad.centerx-70,224);level.player.pos.update(level.player.rect.topleft)
    return game,level,boss


@pytest.mark.parametrize('character',['hombre','mujer'])
@pytest.mark.parametrize('reduced',[False,True])
def test_intro_precedes_fight_freezes_world_and_resumes_once(character,reduced):
    game,level,boss=start(character,reduced)
    before=(level.time,level.player.rect.copy(),boss.hp,[p.rect.copy() for p in level.pages])
    game.input.update([]);game.scenes.update(1/60);scene=game.scenes.top
    assert isinstance(scene,SpotifyBossIntroScene) and not boss.active
    frames=[]
    for t in (.5,2.5,3.4,5.5,8.4,11):
        scene.time=t;scene.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert len(set(frames))==6
    assert before==(level.time,level.player.rect,boss.hp,[p.rect for p in level.pages])
    scene._finish();scene._finish()
    assert game.scenes.top is level and boss.active and boss.hp==4
    assert save.load()['flags'].count(scene.flag)==1
    level.retry();boss=level.bosses[0]
    level.player.rect.midbottom=boss.pad.midbottom;level.player.pos.update(level.player.rect.topleft)
    game.input.update([]);game.scenes.update(1/60)
    assert game.scenes.top is level and boss.active
    pygame.quit()


@pytest.mark.parametrize('at',[.4,3.4,5.5,8.5,11])
def test_skip_keeps_boss_health_and_releases_audio(at,monkeypatch):
    game,level,boss=start();level._arena(introductions_only=True);scene=game.scenes.top
    played=[];original=scene._play
    def play(name):played.append(name);original(name)
    monkeypatch.setattr(scene,'_play',play)
    game.input.update([]);scene.update(at);scene.update(0)
    assert played==[name for t,name in scene.cues if t<=at]
    channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)]);scene.update(.01)
    assert game.scenes.top is level and boss.active and boss.hp==4 and not scene.channels
    assert all(not c.get_busy() and c.get_volume()==1 for c in channels)
    pygame.quit()


def test_muted_large_step_finishes_without_advancing_gameplay_clock():
    game,level,boss=start();game.audio.enabled=False;level._arena(introductions_only=True)
    scene=game.scenes.top;game.input.update([]);scene.update(scene.duration+1)
    assert game.scenes.top is level and level.time==0 and boss.hp==4 and not scene.channels
    pygame.quit()
