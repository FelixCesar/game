from types import SimpleNamespace

import pygame

from general.core.game import Game
from general.core.input import Input
from general.scenes.base_scene import Scene


def test_focus_loss_clears_inputs_and_ignores_background_presses():
    inp = Input()
    inp.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)])
    inp.update([pygame.event.Event(pygame.WINDOWFOCUSLOST)])
    assert not inp.focused and inp.axis_x() == 0 and inp.released('right')
    inp.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
                pygame.event.Event(pygame.JOYBUTTONDOWN, button=7, instance_id=11)])
    assert not inp.held('jump') and not inp.pressed('pause')
    inp.update([pygame.event.Event(pygame.WINDOWFOCUSGAINED)])
    assert inp.focused and not inp.pressed('jump') and inp.axis_x() == 0
    inp.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)])
    assert inp.pressed('right') and inp.axis_x() == 1


def test_focus_loss_cancels_same_frame_confirm_and_stick_polling():
    class Pad:
        def get_numaxes(self):return 2
        def get_numhats(self):return 0
        def get_axis(self, index):return .9 if index == 0 else 0
    inp = Input()
    inp._pads[11] = Pad()
    inp.update([])
    assert inp.axis_x() == 1
    inp.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
                pygame.event.Event(pygame.WINDOWFOCUSLOST)])
    assert inp.axis_x() == 0 and not inp.pressed('confirm')
    inp.update([])
    assert inp.axis_x() == 0


def test_game_freezes_scene_and_resumes_once_then_still_accepts_close(monkeypatch):
    class Recorder(Scene):
        updates = 0
        draws = 0
        def update(self, dt):self.updates += 1
        def draw(self, surface):self.draws += 1
    game = Game()
    game.clock = SimpleNamespace(tick=lambda fps: 16)
    scene = Recorder(game)
    game.scenes.push(scene)
    audio = []
    monkeypatch.setattr(game.audio, 'set_focus', audio.append, raising=False)
    events = []
    monkeypatch.setattr(pygame.event, 'get', lambda: list(events))
    game.tick()
    before = (scene.updates, scene.draws)
    events[:] = [pygame.event.Event(pygame.WINDOWFOCUSLOST)]
    game.tick()
    events.clear()
    game.tick()
    assert (scene.updates, scene.draws) == before and audio == [False]
    events[:] = [pygame.event.Event(pygame.WINDOWFOCUSGAINED)]
    game.tick()
    assert (scene.updates, scene.draws) == (before[0] + 1, before[1] + 1)
    assert audio == [False, True]
    events[:] = [pygame.event.Event(pygame.WINDOWFOCUSLOST), pygame.event.Event(pygame.QUIT)]
    game.tick()
    assert not game.running
    pygame.quit()


def test_audio_focus_pauses_channels_and_stream_without_restarting(monkeypatch):
    game = Game()
    calls = []
    monkeypatch.setattr(pygame.mixer, 'pause', lambda: calls.append('channels_pause'))
    monkeypatch.setattr(pygame.mixer.music, 'pause', lambda: calls.append('music_pause'))
    monkeypatch.setattr(pygame.mixer, 'unpause', lambda: calls.append('channels_resume'))
    monkeypatch.setattr(pygame.mixer.music, 'unpause', lambda: calls.append('music_resume'))
    game.audio.set_focus(False)
    game.audio.set_focus(True)
    assert calls == ['channels_pause', 'music_pause', 'channels_resume', 'music_resume']
    game.audio.enabled = False
    game.audio.set_focus(False)
    assert len(calls) == 4
    pygame.quit()


def test_native_audio_resume_preserves_current_track_and_volume():
    game = Game()
    game.audio.music_volume = .4
    game.audio.set_focus(False)
    game.audio.set_focus(True)
    game.audio.play_music('title.wav')
    game.audio.set_focus(False)
    game.audio.set_focus(True)
    assert game.audio.current_music == 'title.wav' and pygame.mixer.music.get_busy()
    assert abs(pygame.mixer.music.get_volume() - .4) < .01
    pygame.quit()
