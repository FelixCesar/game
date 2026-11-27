"""Ruptura subjetiva y recepción de Cursor."""
import pygame
import pytest
from general.core.game import Game
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene, WINDOW_TIME, RECEPTION_TIME
from niveles._05_escritorio.escena import DesktopScene

@pytest.mark.parametrize('reduced', (False, True))
def test_floor_opens_from_pix_view_without_mutating_sources(reduced):
    game = Game()
    game.save['options'].update(reduce_effects=reduced, fourth_wall=False)
    scene = CrashScene(game, game.presentation)
    scene.step = 'window'
    original = pygame.image.tobytes(scene.world, 'RGBA')
    images = []
    for elapsed in (.3, 1.2):
        scene.timer.start(WINDOW_TIME - elapsed)
        scene.draw_presentation(game.presentation)
        images.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert (images[0] == images[1]) == reduced
    assert pygame.image.tobytes(scene.world, 'RGBA') == original
    assert not scene.shaker.timer.active
    pygame.quit()


def test_cursor_receives_pix_before_the_cut_to_gameplay():
    game = Game()
    game.save['flags'].append('desktop_intro')
    scene = CrashScene(game, game.presentation)
    game.scenes.push(scene)
    scene.step = 'hello'
    scene.timer.start(RECEPTION_TIME)
    calls = []
    draw = scene._contact
    scene._contact = lambda surface, index, **kwargs: (calls.append(index), draw(surface, index, **kwargs))
    scene.draw_presentation(game.presentation)
    assert calls[-1] == 2
    calls.clear()
    scene.timer.start(.4)
    scene.draw_presentation(game.presentation)
    assert not calls
    scene.update(.5)
    assert isinstance(game.scenes.top, DesktopScene)
    desktop = game.scenes.top
    assert desktop.player.rect.centerx == round(scene.pix_pos.x + 8)
    assert desktop.cursor_pos.x == pytest.approx(desktop.player.rect.centerx - 48)
    pygame.quit()


def test_only_the_castle_breaks_not_the_desktop_wallpaper():
    game = Game()
    scene = CrashScene(game, game.presentation)
    canvas = pygame.Surface((1440, 810), pygame.SRCALPHA)
    scene._pov_world(canvas, 1, desktop=False)
    assert canvas.get_at((720, 790)).a == 0
    scene._pov_world(canvas, 1)
    assert canvas.get_at((720, 790)).a == 255
    pygame.quit()


@pytest.mark.parametrize('reduced', (False, True))
def test_falling_hands_react_to_the_fall_and_reduced_effects_remain_still(reduced):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    scene = CrashScene(game, game.presentation)
    scene.step = 'fall'
    frames = []
    for y in (0, 180):
        scene.pix_pos.y = y
        canvas = pygame.Surface((640, 360), pygame.SRCALPHA)
        scene._free_hand(canvas)
        frames.append(pygame.image.tobytes(canvas, 'RGBA'))
    assert (frames[0] == frames[1]) == reduced
    pygame.quit()


def test_grip_slip_release_and_rescue_have_real_contact_and_brake_once(monkeypatch):
    game = Game()
    scene = CrashScene(game, game.presentation)
    for elapsed, expected in ((.6, 0), (1.9, 3), (2.4, 1), (3.5, None)):
        scene.timer.start(WINDOW_TIME - elapsed)
        assert scene._contact_pose() == expected
    assert scene.contacts[0].get_height() == scene.contacts[1].get_height()
    assert abs(scene.contacts[0].get_width() - scene.contacts[1].get_width()) <= 1
    original = pygame.image.tobytes(scene.contacts[2], 'RGBA')
    events = []
    monkeypatch.setattr(game.audio, 'play_sfx', events.append)
    scene.step = 'fall'
    scene.pix_pos.y = 100
    scene.pix_vel = 250
    scene.update(.05)
    assert scene.caught and 70 <= scene.pix_vel < 250
    scene.update(.05)
    scene.draw_presentation(game.presentation)
    assert events.count('intro_grab.wav') == 1
    assert pygame.image.tobytes(scene.contacts[2], 'RGBA') == original
    pygame.quit()


def test_rescue_preview_mixes_mono_and_stereo_events_without_clipping(tmp_path):
    import wave
    from tools.export_castle_entry_preview import mix_effects

    target = tmp_path / 'mix.wav'
    peak = mix_effects(target, ((.1, 'intro_grab.wav'), (.1, 'land.wav')), 2)
    assert 0 < peak < .95
    with wave.open(str(target), 'rb') as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 22050)
        assert source.getnframes() == 2 * 22050
        assert not any(source.readframes(round(.1 * 22050)))


def test_rotation_keeps_the_wrist_contact_fixed():
    game = Game()
    scene = CrashScene(game, game.presentation)
    marker = pygame.Surface((1672, 941), pygame.SRCALPHA)
    marker.fill('white', (547, 567, 7, 7))
    scene.contacts = (*scene.contacts[:2], marker, *scene.contacts[3:])
    pivot = (550 / 1672 * 480, 570 / 941 * 270)
    expected = pygame.Vector2(pivot[0] * .7 * 3, (81 + pivot[1] * .7) * 3)
    for angle in (-3, 0, 3):
        surface = pygame.Surface((1440, 810), pygame.SRCALPHA)
        scene._contact(surface, 2, ratio=.7, offset=(0, 81), angle=angle, pivot=pivot)
        actual = pygame.Vector2(pygame.mask.from_surface(surface).centroid())
        assert actual.distance_to(expected) < 3
    pygame.quit()


def test_camera_parallax_and_spring_settle_without_changing_the_wallpaper_source():
    game = Game()
    scene = CrashScene(game, game.presentation)
    original = pygame.image.tobytes(scene.background, 'RGB')
    scene.caught = True
    scene.step = 'fall'
    scene.pix_pos.y = 120
    scene.pix_vel = 160
    scene.catch_time = .1
    game.scenes.push(scene)
    game.scenes.update(.1)
    assert scene.catch_time == pytest.approx(.2)
    scene.draw_presentation(game.presentation)
    assert pygame.image.tobytes(scene.background, 'RGB') == original
    pygame.quit()


def test_reaching_pose_does_not_duplicate_the_free_hand_and_contact_gets_an_insert(monkeypatch):
    game = Game()
    scene = CrashScene(game, game.presentation)
    scene.step = 'fall'
    scene.pix_pos.y = 70
    monkeypatch.setattr(scene, '_free_hand', lambda surface: pytest.fail('Mano libre duplicada'))
    scene.draw_presentation(game.presentation)
    calls = []
    monkeypatch.setattr(scene, '_wrist_insert', lambda surface: calls.append('contacto'))
    monkeypatch.setattr(scene, '_rescue', lambda surface: calls.append('rescate'))
    scene.caught = True
    scene.catch_time = .1
    scene.draw_presentation(game.presentation)
    scene.catch_time = .4
    scene.draw_presentation(game.presentation)
    assert calls == ['contacto', 'rescate']
    pygame.quit()


def test_grip_rotations_reuse_the_same_pixel_pose(monkeypatch):
    game = Game()
    scene = CrashScene(game, game.presentation)
    calls = []
    rotate = pygame.transform.rotate
    def recorded(image, angle):
        calls.append(angle)
        return rotate(image, angle)
    monkeypatch.setattr(pygame.transform, 'rotate', recorded)
    for angle in (.22, .24):
        scene._contact(game.presentation, 0, angle=angle, pivot=(190, 100))
    assert calls == [.25]
    pygame.quit()


@pytest.mark.parametrize('reduced', (False, True))
def test_wrist_insert_shows_the_pull_and_respects_reduced_effects(reduced):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    scene = CrashScene(game, game.presentation)
    frames = []
    for at in (.05, .2):
        scene.catch_time = at
        surface = pygame.Surface((640, 360), pygame.SRCALPHA)
        scene._wrist_insert(surface)
        frames.append(pygame.image.tobytes(surface, 'RGBA'))
    assert (frames[0] == frames[1]) == reduced
    pygame.quit()
