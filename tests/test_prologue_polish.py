import struct
import wave

import pygame

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._00_inicio.cinematicas.opening_scene import OpeningScene, DURATION
from niveles._00_inicio.arte.prologue_actor import PrologueActor
from niveles._00_inicio.herramientas.generate_intro_audio import generate, SOUNDS
from tools.export_prologue_preview import mix_audio


def test_hand_contact_stays_on_the_same_desk_point_during_resistance():
    game = Game()
    actor = PrologueActor(game.assets)
    screen = pygame.Rect(146,64,188,97)
    surface = pygame.Surface((1440,810),pygame.SRCALPHA)
    for time in (8.05,8.3,8.6,8.85):
        surface.fill((0,0,0,0))
        actor.draw(surface,time,False,screen)
        contact = pygame.Rect(round(actor.CONTACT[0]*3)-5,round(actor.CONTACT[1]*3)-5,10,10)
        assert pygame.mask.from_surface(surface.subsurface(contact),200).count() > 50
    pygame.quit()


def test_grip_is_stable_with_reduced_effects_and_no_audio_is_required():
    game = Game()
    game.save['options']['reduce_effects'] = True
    game.audio.enabled = False
    level = LevelScene(game,'level1')
    opening = OpeningScene(game,level)
    game.scenes.push(opening)
    opening.time = 8.1
    opening.draw_presentation(game.presentation)
    before = pygame.image.tobytes(game.presentation,'RGB')
    opening.time = 8.3
    opening.draw_presentation(game.presentation)
    assert before == pygame.image.tobytes(game.presentation,'RGB')
    opening.update(DURATION)
    assert game.scenes.top is level and not opening.channels
    pygame.quit()


def test_original_stereo_foley_has_headroom_and_correct_duration(tmp_path):
    generate(tmp_path)
    for name, duration in SOUNDS:
        with wave.open(str(tmp_path/name),'rb') as sound:
            assert (sound.getnchannels(),sound.getsampwidth(),sound.getframerate()) == (2,2,22050)
            assert abs(sound.getnframes()/22050-duration) < 1/22050
            samples=struct.unpack(f'<{sound.getnframes()*2}h',sound.readframes(sound.getnframes()))
            assert 0 < max(map(abs,samples)) < 32767*.45
            if name in ('intro_room.wav','intro_pull.wav','intro_fall.wav'):
                assert samples[::2] != samples[1::2]


def test_synchronized_mix_is_eighteen_seconds_with_real_silence_before_the_fall(tmp_path):
    generate(tmp_path)
    target = tmp_path/'mix.wav'
    peak = mix_audio(tmp_path,target)
    assert 0 < peak < .95
    with wave.open(str(target),'rb') as sound:
        assert sound.getnframes() == 18*22050 and sound.getnchannels() == 2
        sound.setpos(round(11.8*22050))
        silence = sound.readframes(round(.8*22050))
        assert not any(silence)


def test_released_person_and_fragments_stay_inside_the_monitor():
    game = Game()
    actor = PrologueActor(game.assets)
    surface = pygame.Surface((1440,810),pygame.SRCALPHA)
    screen = pygame.Rect(146,64,188,97)
    actor.draw(surface,10.4,False,screen)
    assert pygame.Rect(*(value*3 for value in screen)).contains(surface.get_bounding_rect())
    pygame.quit()
