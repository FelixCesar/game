import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene
from niveles._11_spotify.escena import SpotifyScene
from niveles._11_spotify.cinematicas.spotify_entry_scene import SpotifyEntryScene


def open_app(game):
    game.save['flags']=['desktop_intro','recycle_done',*game.save['flags']]
    hub=DesktopScene(game);game.scenes.push(hub)
    hub._open(next(i for i in hub.icons if i.key=='spotify'));return game.scenes.top


@pytest.mark.parametrize('character',['hombre','mujer'])
@pytest.mark.parametrize('reduced',[False,True])
def test_first_frame_is_entry_world_is_frozen_and_revisit_skips(character,reduced):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    scene=open_app(game);assert isinstance(scene,SpotifyEntryScene)
    level=scene.level;before=(level.time,level.player.rect.copy(),[p.rect.copy() for p in level.pages])
    images=[]
    for t in (.5,1.9,3,5.5,8.5):
        scene.time=t;game.scenes.draw(game.surface,game.presentation)
        images.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert len(set(images))==5 and before==(level.time,level.player.rect,[p.rect for p in level.pages])
    scene._finish();scene._finish()
    assert game.scenes.top is level and save.load()['flags'].count('spotify_entry')==1
    assert isinstance(open_app(game),SpotifyScene)
    pygame.quit()


@pytest.mark.parametrize('at',[.5,3,6,9])
def test_skip_restores_channels_without_completing_tracks(at):
    game=Game();scene=open_app(game);game.input.update([]);scene.update(at);channels=list(scene.channels)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)]);scene.update(.01)
    assert game.scenes.top is scene.level and not scene.channels
    assert all(not c.get_busy() and c.get_volume()==1 for c in channels)
    assert not any(c[3] for c in scene.level.consoles) and scene.level.time==0
    pygame.quit()


@pytest.mark.parametrize('flag',['spotify_track_0','spotify_route_done','spotify_done'])
def test_existing_progress_does_not_repeat_entry(flag):
    game=Game();game.save['flags']=[flag];assert isinstance(open_app(game),SpotifyScene);pygame.quit()


def test_muted_large_step_finishes_without_world_tick():
    game=Game();game.audio.enabled=False;scene=open_app(game);game.input.update([])
    scene.update(scene.duration+1)
    assert game.scenes.top is scene.level and scene.level.time==0 and not scene.channels
    pygame.quit()
