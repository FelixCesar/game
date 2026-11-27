import pygame
import pytest

import settings as s
from general.core.game import Game
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene, LAND_TIME, RECEPTION_TIME
from niveles._05_escritorio.escena import DesktopScene, FLOOR_ROW
from general.scenes.dialog_scene import DialogScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_landing_plays_once_keeps_feet_on_taskbar_and_delivers_same_spawn(character, reduced, monkeypatch):
    game = Game()
    game.save['character'] = character
    game.save['options'].update(reduce_effects=reduced, desktop_capture=False, fourth_wall=False)
    sounds = []
    monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
    crash = CrashScene(game, game.presentation)
    game.scenes.push(crash)
    crash.step = 'fall'
    for _ in range(180):
        game.scenes.update(1 / 60)
        if crash.step == 'land':
            break
    assert crash.step == 'land' and crash.timer.remaining == LAND_TIME
    feet = (crash.pix_pos.x + s.TAMANO_BALDOSA / 2, crash.pix_pos.y + s.TAMANO_BALDOSA)
    assert feet[1] == FLOOR_ROW * s.TAMANO_BALDOSA and crash.pix_vel == 0
    assert sounds.count('land.wav') == 1
    assert bool(crash.landing_particles.items) != reduced
    before = crash.pix_pos.copy()
    assert crash.draw_presentation(game.presentation)
    assert crash.pix_pos == before and crash.character == character
    for _ in range(round((LAND_TIME + RECEPTION_TIME + 1) * 60)):
        game.scenes.update(1 / 60)
        if game.scenes.top is not crash:
            break
    for _ in range(20):
        if not isinstance(game.scenes.top, DialogScene):
            break
        game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN),
                           pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
        game.scenes.update(1 / 60)
    desktop = game.scenes.top
    assert isinstance(desktop, DesktopScene)
    assert desktop.player.rect.midbottom == feet
    assert desktop.player.hp == s.VIDA_MAXIMA and sounds.count('land.wav') == 1
    assert game.assets.sound('sounds/land.wav') is not None
    start_x = desktop.player.rect.x
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN),
                       pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)])
    for _ in range(12):
        game.scenes.update(1 / 60)
        game.input.update([])
    assert desktop.player.rect.x > start_x and desktop.player.hp == s.VIDA_MAXIMA
    pygame.quit()
