import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._11_spotify.escena import SpotifyScene
from niveles._05_escritorio.escena import DesktopScene


def start():
    game=Game();game.save['flags']=['desktop_intro','notepad_done','offline_done','word_done','excel_done','recycle_done']
    level=SpotifyScene(game);game.scenes.push(level);return game,level


def tap(game,level,time):
    level.time=time;game.input.update([pygame.event.Event(pygame.KEYUP,key=pygame.K_w)])
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)]);level._puzzles()


def stand(level,key):
    rect=level.consoles[key][1]
    level.player.rect.midbottom=(rect.centerx,224);level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True


def test_requires_consecutive_pulses_and_repeated_or_missed_input_does_not_count():
    game,level=start();stand(level,0)
    tap(game,level,0);assert level.streak==1
    tap(game,level,.02);assert level.streak==1
    tap(game,level,level.BEAT*.5);assert level.streak==0
    tap(game,level,level.BEAT);assert level.streak==1
    game.input.update([]);level.time=3*level.BEAT;level._puzzles();assert level.streak==0
    for i in range(3):tap(game,level,(4+i)*level.BEAT)
    assert level.consoles[0][3] and not level.tilemap.layers['solid'][10][45]
    assert 'spotify_track_0' in save.load()['flags']
    level.retry();assert level.consoles[0][3]
    pygame.quit()


def test_tracks_open_boss_route_but_exit_requires_dj_defeat():
    game,level=start();level._go('desktop');assert game.scenes.top is level
    for key in range(3):
        stand(level,key)
        for i in range(key+3):tap(game,level,(key*10+i)*level.BEAT)
    assert level.word_done
    level._go('desktop');assert game.scenes.top is level and not level.exit_open
    boss=level.bosses[0];boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
    game.scenes.top._finish();level._go('desktop');game.scenes.top._finish()
    assert isinstance(game.scenes.top,DesktopScene)
    assert 'spotify_route_done' in save.load()['flags'] and 'spotify_done' in save.load()['flags']
    assert save.load()['level']=='desktop'
    pygame.quit()


def test_equalizer_warns_before_damage_and_pause_stops_clock_and_pulses(monkeypatch):
    game,level=start();rect=level.equalizers[0];level.player.rect.midbottom=(rect.centerx,224)
    hp=level.player.hp
    for beat,phase in ((0,'safe'),(1,'warn')):
        level.time=beat*level.BEAT;assert level.equalizer_phase==phase
        level._hazards();assert level.player.hp==hp
    level.time=2*level.BEAT;level._hazards();assert level.player.hp==hp-1
    sounds=[];monkeypatch.setattr(game.audio,'play_sfx',sounds.append)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(.01);time=level.time;game.input.update([]);game.scenes.update(5)
    assert level.time==time and not sounds
    pygame.quit()


def test_desktop_unlocks_spotify_only_after_papelera():
    game=Game();game.save['flags']=['desktop_intro','excel_done'];hub=DesktopScene(game)
    icon=next(i for i in hub.icons if i.key=='spotify');assert hub._locked(icon)
    game.save['flags'].append('recycle_done');assert not hub._locked(icon) and hub._guide_target() is icon
    game.scenes.push(hub);hub._open(icon)
    from niveles._11_spotify.cinematicas.spotify_entry_scene import SpotifyEntryScene
    assert isinstance(game.scenes.top,SpotifyEntryScene)
    game.scenes.top._finish();assert isinstance(game.scenes.top,SpotifyScene)
    pygame.quit()


@pytest.mark.parametrize('character',['hombre','mujer'])
@pytest.mark.parametrize('reduced',[False,True])
def test_native_render_and_silent_play_preserve_world(character,reduced):
    game,level=start();game.save['character']=character;game.save['options']['reduce_effects']=reduced;game.audio.enabled=False
    before=(level.player.rect.copy(),level.time,list(game.save['flags']))
    assert level.draw_presentation(game.presentation)
    assert len(level.spotify_art.frames)==4 and min(f.get_height() for f in level.spotify_art.frames)>200
    assert before==(level.player.rect,level.time,game.save['flags'])
    stand(level,0)
    for i in range(3):tap(game,level,i*level.BEAT)
    assert level.consoles[0][3]
    pygame.quit()


def test_missing_art_still_explains_rhythm_controls(monkeypatch):
    from niveles._11_spotify.arte.spotify_art import SpotifyArt
    game,level=start();monkeypatch.setattr(SpotifyArt,'__init__',lambda *a:(_ for _ in ()).throw(OSError('missing')))
    assert not level.draw_presentation(game.presentation)
    level.draw(game.surface);assert pygame.surfarray.array3d(game.surface).std()>0
    pygame.quit()


def test_holding_interact_does_not_automatically_complete_sequence_and_failure_to_save_is_visible(monkeypatch):
    game,level=start();stand(level,0);tap(game,level,0)
    for i in range(1,6):
        game.input.update([]);level.time=i*level.BEAT;level._puzzles()
    assert not level.consoles[0][3]
    monkeypatch.setattr(save,'write',lambda data:False)
    for i in range(3):tap(game,level,(10+i)*level.BEAT)
    assert level.consoles[0][3] and 'no se pudo guardar' in level.banner_text
    pygame.quit()
