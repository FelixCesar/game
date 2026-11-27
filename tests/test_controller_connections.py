import pygame
import pytest

from general.core.input import Input


@pytest.mark.parametrize('button,actions', [(0, ('jump', 'confirm')), (1, ('dash',)),
    (2, ('attack',)), (3, ('glitch',)), (4, ('prev_glitch',)), (5, ('next_glitch',)), (6, ('video_pause',)), (7, ('pause',))])
def test_disconnect_releases_pressed_buttons_and_edges_once(button, actions):
    inp = Input()
    inp.update([pygame.event.Event(pygame.JOYBUTTONDOWN, button=button, instance_id=11)])
    assert all(inp.pressed(action) and inp.held(action) for action in actions)
    inp.update([])
    assert all(inp.held(action) and not inp.pressed(action) for action in actions)
    inp.update([pygame.event.Event(pygame.JOYDEVICEREMOVED, instance_id=11)])
    assert all(inp.released(action) and not inp.held(action) for action in actions)
    inp.update([])
    assert all(not inp.released(action) for action in actions)


def test_two_controllers_do_not_release_each_others_button():
    inp = Input()
    inp.update([pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=11),
                pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=22)])
    inp.update([pygame.event.Event(pygame.JOYBUTTONUP, button=0, instance_id=11)])
    assert inp.held('confirm') and not inp.released('confirm')
    inp.update([pygame.event.Event(pygame.JOYDEVICEREMOVED, instance_id=11)])
    assert inp.held('confirm')
    inp.update([pygame.event.Event(pygame.JOYBUTTONUP, button=0, instance_id=22)])
    assert inp.released('confirm') and not inp.held('confirm')


def test_disconnect_preserves_keyboard_then_keyboard_release_still_works():
    inp = Input()
    inp.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
                pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=11)])
    inp.update([pygame.event.Event(pygame.JOYDEVICEREMOVED, instance_id=11)])
    assert inp.held('jump') and not inp.released('jump')
    inp.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)])
    assert inp.released('jump') and not inp.held('jump')


def test_stick_hat_deadzone_interaction_and_disconnect(monkeypatch):
    class Pad:
        x = 0.49
        y = 0
        hat = (0, 0)
        def get_instance_id(self):return 11
        def get_numaxes(self):return 2
        def get_numhats(self):return 1
        def get_axis(self, index):return (self.x, self.y)[index]
        def get_hat(self, index):return self.hat
    pad = Pad()
    monkeypatch.setattr(pygame.joystick, 'Joystick', lambda index: pad)
    inp = Input()
    inp.update([pygame.event.Event(pygame.JOYDEVICEADDED, device_index=0)])
    assert inp.axis_x() == 0
    pad.x = .51
    inp.update([])
    assert inp.axis_x() == 1 and inp.pressed('right')
    pad.x = 0
    pad.hat = (0, 1)
    inp.update([])
    assert inp.released('right') and inp.pressed('interact') and inp.held('up')
    inp.update([pygame.event.Event(pygame.JOYDEVICEREMOVED, instance_id=11)])
    assert inp.released('interact') and not inp.held('up')


@pytest.mark.parametrize('desktop', [False, True])
def test_controller_pause_confirm_and_reconnect_work_in_both_worlds(desktop):
    from general.core.game import Game
    from niveles._05_escritorio.escena import DesktopScene
    from general.scenes.level_scene import LevelScene
    from general.scenes.pause_scene import PauseScene

    game = Game()
    game.save['flags'] = ['desktop_intro']
    level = DesktopScene(game) if desktop else LevelScene(game, 'level1')
    game.scenes.push(level)
    for device in (11, 22):
        game.input.update([pygame.event.Event(pygame.JOYBUTTONDOWN, button=7, instance_id=device)])
        game.scenes.update(0)
        assert isinstance(game.scenes.top, PauseScene)
        before = level.player.rect.copy()
        game.input.update([pygame.event.Event(pygame.JOYBUTTONUP, button=7, instance_id=device),
                           pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=device)])
        game.scenes.update(0)
        assert game.scenes.top is level and level.player.rect == before
        game.input.update([pygame.event.Event(pygame.JOYDEVICEREMOVED, instance_id=device)])
        assert not game.input.held('confirm')
    pygame.quit()
