"""Presentación del Guardián: pausa real, omisión y combate sin repetición."""

import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.level_scene import LevelScene


def enter_arena(game, level):
    boss = level.bosses[0]
    level.player.rect.midbottom = (boss.rect.left - 64, boss.rect.bottom)
    level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground = True
    game.input.update([])
    game.scenes.update(1 / 60)
    return boss


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
@pytest.mark.parametrize('time', (0, 3, 6, 7.8, 8.4, 10, 12.5, 15, 17.8))
def test_intro_freezes_combat_and_skip_starts_the_same_fight(character, reduced, time):
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    game.save['level'] = 'level2'
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = enter_arena(game, level)
    scene = game.scenes.top
    assert isinstance(scene, GuardianIntroScene) and not boss.active
    before = (level.player.rect.copy(), level.player.hp, boss.rect.copy(), boss.hp,
              boss.windup.remaining, boss.slash.remaining, level.time)
    progress = copy.deepcopy(game.save)
    scene.time = time
    scene.update(.01)
    game.scenes.draw(game.surface, game.presentation)
    assert before == (level.player.rect, level.player.hp, boss.rect, boss.hp,
                      boss.windup.remaining, boss.slash.remaining, level.time)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    game.scenes.update(0)
    assert game.scenes.top is level and boss.active and not scene.channels
    assert boss.attack_rect() is None and boss.slash_clock.active
    progress['flags'].append(GuardianIntroScene.FLAG)
    assert save.load() == game.save == progress
    pygame.quit()


def test_completion_retry_and_continue_skip_the_seen_introduction():
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene
    from general.scenes.loading_scene import LoadingScene
    from test_loading import finish_loading

    game = Game()
    game.save['level'] = 'level2'
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = enter_arena(game, level)
    scene = game.scenes.top
    game.audio.enabled = False
    scene.update(scene.DURATION)
    assert game.scenes.top is level and boss.active
    level.retry()
    boss = enter_arena(game, level)
    assert game.scenes.top is level and boss.active
    game.save = save.load()
    game.scenes.replace(LoadingScene(game, 'level2'))
    finish_loading(game)
    level = game.scenes.top
    boss = enter_arena(game, level)
    assert game.scenes.top is level and boss.active
    assert game.save['flags'].count(GuardianIntroScene.FLAG) == 1
    pygame.quit()


def test_arrival_freezes_before_contact_damage_or_attacks(monkeypatch):
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = level.bosses[0]
    level.player.rect.midbottom = boss.rect.midbottom
    level.player.pos.update(level.player.rect.topleft)
    before = level.player.hp, boss.hp
    monkeypatch.setattr(level, '_combat', lambda dt: pytest.fail('Combate antes de la presentación'))
    game.scenes.update(1 / 60)
    assert isinstance(game.scenes.top, GuardianIntroScene)
    assert (level.player.hp, boss.hp) == before
    pygame.quit()


def test_start_skips_and_stops_every_cue_once(monkeypatch):
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    level = LevelScene(game, 'level2')
    played, stopped = [], []

    class Channel:
        def set_volume(self, volume):
            pass

        def stop(self):
            stopped.append(True)

    class Sound:
        def __init__(self, path):
            self.path = path

        def set_volume(self, volume):
            assert volume == game.audio.sfx_volume

        def play(self, loops=0):
            played.append((self.path, loops))
            return Channel()

    monkeypatch.setattr(game.assets, 'sound', Sound)
    scene = GuardianIntroScene(game, level, level.bosses[0])
    game.scenes.push(level)
    game.scenes.push(scene)
    scene.update(15)
    scene.update(.1)
    assert played == [('sounds/castle_ambience.wav', -1)] + [
        (f'sounds/{name}', 0) for _, name in scene.CUES]
    game.input.update([pygame.event.Event(pygame.JOYBUTTONDOWN, button=7, instance_id=0)])
    scene.update(0)
    assert game.scenes.top is level and not scene.channels
    assert len(stopped) == len(played) and scene.boss.active
    pygame.quit()


def test_reduced_speech_is_static_and_original_guardian_art_is_untouched():
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    game.save['options']['reduce_effects'] = True
    level = LevelScene(game, 'level2')
    scene = GuardianIntroScene(game, level, level.bosses[0])
    source = game.assets.image('art/enemigos/guardian_fase1_fuente_v1.png')
    before = pygame.image.tobytes(source, 'RGBA')
    frames = []
    for time in (2.4, 3.8):
        scene.time = time
        scene.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert frames[0] == frames[1]
    assert before == pygame.image.tobytes(source, 'RGBA')
    pygame.quit()


def test_dead_player_does_not_trigger_presentation():
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    level.player.hp = 0
    boss = enter_arena(game, level)
    assert game.scenes.top is level and not boss.active
    assert GuardianIntroScene.FLAG not in game.save['flags']
    pygame.quit()


def test_cuts_are_fixed_and_the_challenge_music_survives_the_handoff(monkeypatch):
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = enter_arena(game, level)
    scene = game.scenes.top
    for start, end in ((2.1, 4.9), (7.5, 8.2), (9.5, 12.3)):
        scene.time = start
        shot = scene._shot()
        scene.time = end
        assert scene._shot() == shot and shot[2] < 480
    scene.time = 14.3
    scene.update(.2)
    assert game.audio.current_music == scene.MUSIC
    monkeypatch.setattr(pygame.mixer.music, 'play', lambda *args: pytest.fail('Tema reiniciado'))
    scene.update(scene.DURATION)
    assert game.scenes.top is level and boss.active
    assert game.audio.current_music == scene.MUSIC
    pygame.quit()


def test_original_guardian_music_is_a_stereo_loop_with_headroom(tmp_path):
    from array import array
    import wave
    from niveles._02_castillo.herramientas.generate_guardian_music import DURATION, generate

    generate(tmp_path)
    with wave.open(str(tmp_path / 'music/guardian.wav'), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        assert source.getnframes() == DURATION * 22050
        samples = array('h', source.readframes(source.getnframes()))
    assert .2 < max(map(abs, samples)) / 32767 < .4
    assert samples[::2] != samples[1::2]
    assert max(abs(samples[-2 + channel] - samples[channel]) for channel in (0, 1)) < 32767 * .02


def test_guardian_preview_uses_the_audio_clock_and_has_mix_headroom(tmp_path):
    import wave
    from tools.export_castle_entry_preview import mix_guardian_audio
    from tools.export_prologue_preview import write_player
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    target = tmp_path / 'mezcla.wav'
    assert 0 < mix_guardian_audio(target) < .95
    with wave.open(str(target), 'rb') as source:
        assert source.getnframes() == GuardianIntroScene.DURATION * 22050
        assert source.getnchannels() == 2
    write_player(tmp_path, 360, 30, 20, 'Guardián')
    html = (tmp_path / 'index.html').read_text(encoding='utf-8')
    assert 'audio.currentTime*20' in html and 'currentTime*10' not in html
    assert 'Guardián' in html and 'FRAMES' not in html and 'STRIPS' not in html
    assert 'onseeked' in html and 'image.onerror=reject' in html


@pytest.mark.parametrize('action', ('retry', 'victory'))
def test_guardian_theme_stops_when_leaving_the_fight(action):
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene

    game = Game()
    level = LevelScene(game, 'level2')
    game.scenes.push(level)
    boss = enter_arena(game, level)
    scene = game.scenes.top
    scene.update(scene.DURATION)
    assert game.audio.current_music == GuardianIntroScene.MUSIC
    if action == 'retry':
        level.retry()
    else:
        level._on_enemy_killed(boss)
    assert game.audio.current_music != GuardianIntroScene.MUSIC
    pygame.quit()
