from general.core.resources import resource_path
import wave
from pathlib import Path
import numpy as np
import pygame
import pytest
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene
from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene
from niveles._10_papelera.cinematicas.recycle_ending_scene import RecycleEndingScene
from niveles._10_papelera.herramientas.generate_recycle_audio import TRACKS


@pytest.mark.parametrize('name',TRACKS)
def test_packaged_music_has_headroom_stereo_and_clean_loop_seam(name):
    with wave.open(str(resource_path(Path('music') / name)),'rb') as audio:
        assert (audio.getnchannels(),audio.getsampwidth(),audio.getframerate())==(2,2,22050)
        samples=np.frombuffer(audio.readframes(audio.getnframes()),dtype='<i2').reshape(-1,2).astype(float)/32767
    tempo,beats,peak=TRACKS[name]
    assert abs(len(samples)/22050-beats*60/tempo)<1/22050
    assert abs(np.max(np.abs(samples))-peak)<.0001
    assert .02<np.sqrt(np.mean(samples**2))<.15 and abs(np.mean(samples))<.005
    assert np.mean((samples[:,0]-samples[:,1])**2)>1e-5
    if name!='recycle_restored.wav':assert np.max(np.abs(samples[0]-samples[-1]))<=2/32767
    else:assert np.max(np.abs(samples[[0,-1]]))<.001


@pytest.mark.parametrize('seen',[False,True])
def test_exploration_and_both_boss_entry_paths_use_their_own_music(seen):
    game=Game();game.save['flags']=['desktop_intro']+[f'recycle_restored_{i}' for i in range(3)]
    if seen:game.save['flags'].append('recycle_boss_intro')
    level=RecycleScene(game);game.scenes.push(level)
    assert game.audio.current_music=='recycle.wav'
    level.player.rect.midbottom=(164*16+20,224);level.player.pos.update(level.player.rect.topleft)
    level._arena()
    if not seen:
        assert isinstance(game.scenes.top,RecycleBossIntroScene)
        game.scenes.top._finish()
    assert game.audio.current_music=='recycle_boss.wav'
    level._arena();assert game.audio.current_music=='recycle_boss.wav'
    pygame.quit()


@pytest.mark.parametrize('silent',[False,True])
def test_victory_stinger_is_once_and_skip_resumes_exploration(silent,monkeypatch):
    game=Game();game.save['flags']=['desktop_intro'];level=RecycleScene(game);game.scenes.push(level)
    if silent:game.audio.stop_music();game.audio.enabled=False
    calls=[];original=game.audio.play_music
    def play(name,loop=True):calls.append((name,loop));original(name,loop)
    monkeypatch.setattr(game.audio,'play_music',play)
    scene=RecycleEndingScene(game,level);game.scenes.push(scene)
    assert calls==[('recycle_restored.wav',False)]
    assert game.audio.current_music==(None if silent else 'recycle_restored.wav')
    scene._finish();scene._finish()
    assert calls==[('recycle_restored.wav',False),('recycle.wav',True)]
    assert game.audio.current_music==(None if silent else 'recycle.wav')
    pygame.quit()
