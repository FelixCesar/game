import pygame

from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene


def test_cursor_follows_player_motion_without_changing_platforms_or_health():
    game = Game()
    scene = DesktopScene(game)
    start = scene.cursor_pos.copy()
    platforms = tuple(tuple(row) for row in scene.tilemap.layers['platforms'])
    hp = scene.player.hp
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)])
    for _ in range(30):
        scene.update(1 / 60)
        game.input.update([])
    assert scene.cursor_pos.x > start.x
    assert scene.player.hp == hp
    assert tuple(tuple(row) for row in scene.tilemap.layers['platforms']) == platforms
    scene.restart()
    assert not scene._cursor_goal(scene.cursor_pos).colliderect(scene.player.rect.inflate(10, 10))
    pygame.quit()


def test_cursor_avoids_character_and_labels_and_reduced_animation_is_static():
    game = Game()
    game.save['options']['reduce_effects'] = True
    scene = DesktopScene(game)
    frames = []
    protected = [pygame.Rect(190, 190, 80, 40)]
    for time in (0, 1):
        scene.time = time
        image = pygame.Surface((480, 270), pygame.SRCALPHA)
        before = scene.cursor_pos.copy()
        box = scene._cursor_goal(scene.cursor_pos, protected)
        scene._draw_cursor(image)
        assert not box.colliderect(scene.player.rect.inflate(10, 10))
        assert not any(box.colliderect(rect) for rect in protected)
        assert scene.cursor_pos == before
        frames.append(pygame.image.tobytes(image, 'RGBA'))
    assert frames[0] == frames[1]
    assert scene._guide_target().key == 'notepad'
    game.save['flags'].append('notepad_done')
    assert scene._guide_target().key == 'chrome'
    pygame.quit()


def test_cursor_jump_and_direction_changes_do_not_teleport():
    game = Game()
    scene = DesktopScene(game)
    previous = scene.cursor_pos.copy()
    airborne = False
    for tick in range(150):
        events = []
        if tick == 5:
            events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
                      pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)]
        if tick == 35:
            events = [pygame.event.Event(pygame.KEYUP, key=pygame.K_RIGHT),
                      pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)]
        game.input.update(events)
        scene.update(1 / 60)
        assert scene.cursor_pos.distance_to(previous) <= 6.001
        box = pygame.Rect(round(scene.cursor_pos.x), round(scene.cursor_pos.y), 40, 34)
        assert not box.colliderect(scene.player.rect)
        previous = scene.cursor_pos.copy()
        airborne |= scene.player.vel.y < -30
    assert airborne and scene.player.hp == 5
    pygame.quit()
