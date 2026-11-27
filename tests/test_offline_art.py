"""Arte final de Chrome conserva física y ofrece avisos sin parpadeos."""
from pathlib import Path
from general.core.resources import resource_path
import pygame
import pytest
from general.core.game import Game
from niveles._07_chrome.escena import OfflineScene
from niveles._07_chrome.arte.offline_art import OfflineArt


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_native_art_keeps_map_entities_and_character_sources(character, reduced):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = OfflineScene(game)
    before = {name: tuple(tuple(row) for row in cells) for name, cells in level.tilemap.layers.items()}
    boxes = [entity.rect.copy() for entity in (level.player, *level.enemies, *level.antennas)]
    assert level.draw_presentation(game.presentation)
    assert isinstance(level.offline_art, OfflineArt)
    assert boxes == [entity.rect for entity in (level.player, *level.enemies, *level.antennas)]
    assert before == {name: tuple(tuple(row) for row in cells) for name, cells in level.tilemap.layers.items()}
    frames, _ = level.offline_art.animations['idle']
    assert frames[0][0].get_parent() is game.assets.image(f'art/personajes/{character}_reposo_fuente_v1.png')
    pygame.quit()


def test_dino_poses_match_gameplay_and_warning_never_disappears():
    game = Game()
    level = OfflineScene(game)
    level.draw_presentation(game.presentation)
    art = level.offline_art
    assert len(art.dino) == len(art.desert) == 8
    boss = level.bosses[0]
    for state, pose in (('idle', 0), ('warn', 3), ('charge', 4), ('jump', 5), ('roar', 6)):
        boss.state = state
        assert art.dino_pose(boss, 0, True) == pose
    boss.state = 'warn'
    for time in (0, .08, .16):
        image = pygame.Surface((480, 270), pygame.SRCALPHA)
        art.draw_dino(image, boss, pygame.Rect(200, 150, 40, 48), time, False, 1)
        assert pygame.mask.from_surface(image.subsurface((180, 150, 100, 48))).count() > 0
    pygame.quit()


def test_birds_have_eye_pivots_and_render_does_not_consume_animation():
    game = Game()
    level = OfflineScene(game)
    level.draw_presentation(game.presentation)
    art = level.offline_art
    assert len(art.bird_pivots) == 4
    for frame, pivot in zip(art.desert[:4], art.bird_pivots):
        assert frame.get_rect().collidepoint(pivot)
    assert level.time == level.run_time == 0
    pygame.quit()

@pytest.mark.parametrize('name,duration', (('offline_warn.wav', .32), ('offline_roar.wav', .75), ('offline_charge.wav', .24)))
def test_chrome_sounds_exist_with_headroom(name, duration):
    import wave
    from array import array
    import settings as s
    with wave.open(str(resource_path(Path('sounds') / name, s.CARPETA_RECURSOS)),'rb') as sound:
        assert sound.getnchannels()==2 and sound.getsampwidth()==2
        assert sound.getnframes()/sound.getframerate()==pytest.approx(duration,abs=1/22050)
        samples=array('h',sound.readframes(sound.getnframes()))
        assert 0<max(map(abs,samples))<32767*.5


def test_boss_warning_sound_is_not_repeated_every_frame(monkeypatch):
    game=Game();level=OfflineScene(game);game.scenes.push(level)
    boss=level.bosses[0];boss.active=True;boss._set('idle')
    monkeypatch.setattr(boss.rng,'choice',lambda options:'charge')
    calls=[];monkeypatch.setattr(game.audio,'play_sfx',calls.append)
    level.update(0);level.update(0)
    assert boss.state=='warn'
    assert calls.count('offline_warn.wav')==1
    pygame.quit()


def test_missing_chrome_art_has_playable_fallback(tmp_path):
    game=Game();level=OfflineScene(game)
    game.assets.root=tmp_path
    assert level.draw_presentation(game.presentation) is False
    level.draw(game.surface)
    assert not level.player.dead
    pygame.quit()


def test_chrome_music_is_stereo_loop_with_headroom():
    from array import array
    import wave
    import settings as s
    with wave.open(str(resource_path('music/offline.wav', s.CARPETA_RECURSOS)),'rb') as music:
        assert (music.getnchannels(),music.getsampwidth(),music.getframerate())==(2,2,22050)
        assert music.getnframes()/22050==pytest.approx(32*60/132,abs=1/22050)
        samples=array('h',music.readframes(music.getnframes()))
    assert 0<max(map(abs,samples))<32767*.25
    assert max(abs(samples[i]-samples[-2+i]) for i in (0,1))<32767*.03
