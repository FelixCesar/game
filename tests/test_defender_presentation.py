import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.dialog_scene import DialogScene


@pytest.mark.parametrize('reduced', (False, True))
def test_defender_waits_for_intro_never_hurts_and_plays_cues_once(reduced, monkeypatch):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    sounds = []
    monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
    scene = DesktopScene(game)
    game.scenes.push(scene)
    assert isinstance(game.scenes.top, DialogScene)
    game.scenes.update(.1)
    assert scene.sweep == 0 and not sounds
    for _ in range(20):
        if game.scenes.top is scene:
            break
        game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN),
                           pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
        game.scenes.update(1 / 60)
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])
    scene.update(0)
    scene.update(0)
    assert sounds == ['defender_scan.wav']
    hp = scene.player.hp
    start_x = scene.player.rect.x
    for tick in range(int((s.DEFENSOR_BARRIDO_TIEMPO + 1.5) * 60)):
        keys = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)] if tick == 0 else (
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_RIGHT)] if tick == 30 else [])
        game.input.update(keys)
        scene.update(1 / 60)
    assert scene.player.rect.x > start_x
    assert scene.player.hp == hp and scene.sweep < 0 and not scene.scan_notice.active
    assert sounds == ['defender_scan.wav', 'defender_clear.wav']
    resumed = DesktopScene(game)
    resumed.on_enter()
    resumed.update(.1)
    assert resumed.sweep < 0 and sounds == ['defender_scan.wav', 'defender_clear.wav']
    pygame.quit()


def test_reduced_defender_only_draws_notification_without_fullscreen_beam():
    game = Game()
    scene = DesktopScene(game)
    scene.sweep = .4
    game.save['options']['reduce_effects'] = True
    image = pygame.Surface((480, 270), pygame.SRCALPHA)
    scene._draw_sweep(image)
    assert image.get_bounding_rect().left >= 290
    assert image.get_bounding_rect().bottom <= 68
    game.save['options']['reduce_effects'] = False
    image.fill((0, 0, 0, 0))
    scene._draw_sweep(image)
    assert image.get_bounding_rect().left < 250
    assert image.get_bounding_rect().bottom == 256
    pygame.quit()
