from general.core.resources import resource_path
import wave
from pathlib import Path
import numpy as np
import pygame
import pytest
from general.core.game import Game
from general.core.spotify_music import SpotifyMusic
from niveles._11_spotify.escena import SpotifyScene
from general.scenes.pause_scene import PauseScene
from niveles._11_spotify.cinematicas.spotify_ending_scene import SpotifyEndingScene
from niveles._11_spotify.herramientas.generate_spotify_music import TRACKS,BEAT


@pytest.mark.parametrize('name',TRACKS)
def test_packaged_tracks_have_headroom_and_silent_beat_boundaries(name):
    with wave.open(str(resource_path(Path('music') / name)),'rb') as source:
        assert (source.getframerate(),source.getnchannels(),source.getsampwidth())==(22050,2,2)
        data=np.frombuffer(source.readframes(source.getnframes()),dtype='<i2').reshape(-1,2).astype(float)/32767
    assert abs(np.max(np.abs(data))-TRACKS[name])<.0001
    assert .02<np.sqrt(np.mean(data**2))<.15 and abs(data.mean())<.005
    assert np.mean((data[:,0]-data[:,1])**2)>1e-5
    assert len(data)==round((9 if name=='spotify_restored.wav' else 20)*22050)
    if name!='spotify_restored.wav':
        for beat in range(32):
            a=round(beat*BEAT*22050);b=round((beat+1)*BEAT*22050)-1
            assert np.max(np.abs(data[[a,b]]))<.0001


def test_score_uses_level_phase_restarts_after_pause_and_respects_music_volume():
    game=Game();score=SpotifyMusic(game.audio,BEAT);game.audio.music_volume=.25
    time=2.2*BEAT;score.update(time)
    sound=score.channel.get_sound();assert sound
    assert abs(sound.get_length()-.8*BEAT)<.001
    # SDL aplica primero la entrada de 4 ms; comprobar el volumen al terminar la rampa.
    pygame.time.delay(25)
    assert abs(score.channel.get_volume()-.25)<.01
    score.update(time+.001);assert score.channel.get_sound() is sound
    game.audio.play_sfx('ui_confirm.wav');assert score.channel.get_sound() is sound
    score.stop();assert not score.channel.get_busy()
    score.update(time,boss=True);assert score.key[0]=='spotify_boss.wav'
    assert abs(score.channel.get_sound().get_length()-.8*BEAT)<.001
    game.audio.music_volume=0;score.update(time,boss=True);assert score.channel.get_volume()==0
    game.audio.enabled=False;score.update(time);assert not score.channel.get_busy()
    pygame.quit()


def test_pause_and_cinematic_stop_score_and_victory_is_non_looping(monkeypatch):
    game=Game();game.save['flags']=['desktop_intro','spotify_done'];level=SpotifyScene(game);game.scenes.push(level)
    game.input.update([]);level.update(0);assert level.score.channel.get_busy()
    game.scenes.push(PauseScene(game,level));assert not level.score.channel.get_busy()
    game.scenes.pop();level.update(0);assert level.score.channel.get_busy()
    calls=[];original=game.audio.play_music
    def play(name,loop=True):calls.append((name,loop));original(name,loop)
    monkeypatch.setattr(game.audio,'play_music',play)
    scene=SpotifyEndingScene(game,level);game.scenes.push(scene)
    assert not level.score.channel.get_busy() and calls==[('spotify_restored.wav',False)]
    assert game.audio.current_music=='spotify_restored.wav'
    scene._finish();assert game.audio.current_music is None
    level.update(0);assert level.score.channel.get_busy()
    level.on_exit();assert not level.score.channel.get_busy()
    pygame.quit()


def test_successful_dj_pause_silences_track_until_next_bar():
    game=Game();game.save['flags']=['desktop_intro','spotify_dj_intro']+[f'spotify_track_{i}' for i in range(3)]
    level=SpotifyScene(game);game.scenes.push(level);game.input.update([]);level.update(0)
    boss=level.bosses[0];boss.activate();level.time=3.1*level.BEAT
    level.player.rect.midbottom=boss.pad.midbottom;level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)]);level.update(0)
    assert boss.hp==3 and not level.score.channel.get_busy()
    game.input.update([]);level.time=4*level.BEAT;level.update(0)
    assert level.score.channel.get_busy() and level.score.key[0]=='spotify_boss.wav'
    game.audio.enabled=False;level.update(0);assert not level.score.channel.get_busy()
    pygame.quit()
