"""Pulido del Bloc: guía de recorrido, respuesta del puzzle y salida legible."""
from general.core.resources import resource_path
import pygame
import pytest
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.arte.notepad_art import NotepadArt


def hit(level, key):
    level.player.hit_ids.clear()
    level.player.sword_rect = lambda: key.rect.copy()
    level._puzzles()
    del level.player.sword_rect


def test_puzzle_explains_success_reset_and_exit_without_losing_health():
    game = Game()
    level = LevelScene(game, 'notepad')
    hp = level.player.hp
    hit(level,level.letter_keys[0])
    assert '1/7' in level.banner_text and 'U' in level.banner_text
    hit(level,level.letter_keys[2])
    assert level.next_letter == 0 and not any(k.lit for k in level.letter_keys)
    assert 'G' in level.banner_text and 'Orden incorrecto' in level.banner_text
    for boss in list(level.bosses):
        boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
    for key in level.letter_keys:
        hit(level, key)
    assert level.word_done and 'escritorio' in level.banner_text
    assert level.player.hp==hp
    pygame.quit()


def test_objective_follows_sections_and_completion():
    game = Game()
    level = LevelScene(game, 'notepad')
    assert '00' in NotepadArt.objective(level)
    level._fire('start_chase')
    assert '02' in NotepadArt.objective(level)
    level.chasers[0].active = False
    level.player.rect.bottom = 30 * 16
    assert '03' in NotepadArt.objective(level)
    level.player.rect.bottom=18*16
    assert '04' in NotepadArt.objective(level) and 'golpea' in NotepadArt.objective(level)
    level.word_done=True
    assert 'escritorio' in NotepadArt.objective(level)
    pygame.quit()


@pytest.mark.parametrize('solved',(False,True))
def test_exit_art_and_hud_preserve_world_and_fit_panels(solved,monkeypatch):
    game = Game()
    level = LevelScene(game, 'notepad')
    level.word_done = solved
    exit_rect=level.exits[0].rect.copy()
    sizes = []
    original = level.hud.draw
    def draw(surface,*args):
        sizes.append(surface.get_size())
        return original(surface, *args)
    monkeypatch.setattr(level.hud,'draw',draw)
    assert level.draw_presentation(game.presentation)
    assert sizes==[(145,29)]
    image=pygame.Surface((480,270),pygame.SRCALPHA)
    level.notepad_art.draw_exit(image,level,(0,exit_rect.y-50))
    assert image.get_bounding_rect()==exit_rect.move(0,50-exit_rect.y)
    assert level.exits[0].rect==exit_rect
    pygame.quit()

@pytest.mark.parametrize('reduced,expected', ((False, 6), (True, 1)))
def test_puzzle_feedback_happens_once_per_swing_and_respects_reduced_effects(reduced, expected, monkeypatch):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    level = LevelScene(game, 'notepad')
    sounds, particles = [], []
    monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
    monkeypatch.setattr(level.particles, 'emit', lambda *args, **kwargs: particles.append(args))
    key = level.letter_keys[0]
    level.player.sword_rect = lambda: key.rect.copy()
    level._puzzles()
    level._puzzles()
    assert level.next_letter == 1
    assert sounds == ['pickup.wav']
    assert len(particles) == 1 and particles[0][1] == expected
    for boss in list(level.bosses):
        boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
    for key in level.letter_keys[1:]:
        hit(level, key)
    assert sounds.count('checkpoint.wav') == 1
    assert sounds.count('pickup.wav') == 7
    pygame.quit()

@pytest.mark.parametrize('name,seconds', (('music/notepad.wav', 16), ('sounds/pickup.wav', .18), ('sounds/checkpoint.wav', .6),
    ('sounds/sword.wav', .14), ('sounds/hurt.wav', .22), ('sounds/glitch_clip.wav', .24)))
def test_notepad_audio_resources_are_playable_and_have_headroom(name, seconds):
    from array import array
    import sys
    import wave
    import settings as s
    with wave.open(str(resource_path(name, s.CARPETA_RECURSOS)), 'rb') as audio:
        assert (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) == (2, 2, 22050)
        assert audio.getnframes() / 22050 == pytest.approx(seconds, abs=1/22050)
        samples = array('h', audio.readframes(audio.getnframes()))
    if sys.byteorder != 'little':
        samples.byteswap()
    assert 0 < max(map(abs, samples)) < 32767 * .45
    if name.startswith('music'):
        assert max(abs(samples[i] - samples[-2+i]) for i in (0, 1)) < 32767 * .02
    game = Game()
    if name.startswith('sounds'):
        assert game.assets.sound(name) is not None
    pygame.quit()


def test_completed_keys_remain_green_in_native_render():
    game = Game()
    level = LevelScene(game, 'notepad')
    for boss in list(level.bosses):
        boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
    for key in level.letter_keys:
        hit(level, key)
    level.player.rect.midbottom = (90, 18 * 16)
    level.camera.update(level.player.rect, 0, snap=True)
    level.draw_presentation(game.presentation)
    ox, oy = level.camera.offset
    scale = game.presentation.get_width() / 480
    for boss in list(level.bosses):
        boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
    for key in level.letter_keys:
        rect = key.rect.move(-ox, -oy)
        rect = pygame.Rect(round(rect.x*scale), round(rect.y*scale), round(rect.w*scale), round(rect.h*scale))
        colors = pygame.surfarray.array3d(game.presentation.subsurface(rect))
        assert ((colors == pygame.Color(NotepadArt.WORD_DONE)[:3]).all(axis=2)).any(), key.letter
    pygame.quit()

def test_completed_bloc_unlocks_chrome_after_restarting_game():
    from niveles._05_escritorio.escena import DesktopScene
    game = Game()
    game.save['character'] = 'mujer'
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'notepad')
    game.scenes.push(level)
    for boss in list(level.bosses):
        boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
    for key in level.letter_keys:
        hit(level, key)
    level._go('desktop')
    from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
    assert isinstance(game.scenes.top, NotepadCinematicScene)
    game.scenes.top.update(NotepadCinematicScene.EXIT_DURATION)
    restored = Game()
    assert restored.save['level'] == 'desktop'
    assert restored.save['character'] == 'mujer'
    assert restored.save['options']['reduce_effects'] is True
    desktop = DesktopScene(restored)
    chrome = next(icon for icon in desktop.icons if icon.key == 'chrome')
    assert not desktop._locked(chrome)
    assert restored.save['flags'].count('notepad_done') == 1
    pygame.quit()
