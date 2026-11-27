import pygame

from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene


def test_desktop_uses_seven_detailed_icons_without_changing_platforms_or_destinations():
    game = Game()
    scene = DesktopScene(game)
    source = game.assets.image('art/escritorio/iconos_fuente_v1.png')
    before = pygame.image.tobytes(source, 'RGBA')
    platforms = tuple(tuple(row) for row in scene.tilemap.layers['platforms'])
    targets = [(icon.key, icon.target, icon.rect.copy()) for icon in scene.icons]
    assert len(scene.icon_art.icons) == 11
    assert all(min(image.get_size()) > 200 or name in scene.icon_art.native
               for name, image in scene.icon_art.icons.items() if name not in ('explorer', 'youtube', 'root'))
    assert all(scene.icon_art.icons[name].get_size() == (64, 64) or name in scene.icon_art.native
               for name in ('explorer', 'youtube', 'root'))
    assert scene.background.get_size() == game.presentation.get_size()
    assert scene.draw_presentation(game.presentation)
    for icon in scene.icons:
        labels = scene.icon_art.draw(game.presentation, icon, scene._locked(icon), 3)
        assert labels.bottom <= 256 * 3
        assert game.presentation.get_rect().contains(labels)
    assert tuple(tuple(row) for row in scene.tilemap.layers['platforms']) == platforms
    assert [(icon.key, icon.target, icon.rect) for icon in scene.icons] == targets
    assert pygame.image.tobytes(source, 'RGBA') == before
    chrome = next(icon for icon in scene.icons if icon.key == 'chrome')
    assert scene._locked(chrome)
    game.save['flags'].append('notepad_done')
    assert not scene._locked(chrome)
    scene.draw_presentation(game.presentation)
    assert scene._guide_target().key == 'chrome'
    pygame.quit()


def test_desktop_preserves_in_memory_optional_background():
    game = Game()
    capture = pygame.Surface(game.presentation.get_size())
    capture.fill('#112233')
    scene = DesktopScene(game, capture)
    scene.draw_presentation(game.presentation)
    assert scene.background is capture
    assert game.presentation.get_at((700, 30))[:3] == (17, 34, 51)
    pygame.quit()


def test_missing_detailed_icons_keeps_desktop_accessible(monkeypatch):
    game = Game()
    original = game.assets.image
    monkeypatch.setattr(game.assets, 'image', lambda name: pygame.Surface((16, 16))
                        if name == 'art/escritorio/iconos_fuente_v1.png' else original(name))
    scene = DesktopScene(game)
    assert scene.draw_presentation(game.presentation)
    assert len(scene.icon_art.icons) == 11 and scene._guide_target().key == 'notepad'
    pygame.quit()


def test_supplied_logos_override_generated_icons_and_firefox_is_a_platform():
    game = Game()
    scene = DesktopScene(game)
    for name in ('spotify', 'whatsapp', 'firefox'):
        source = game.assets.image(f'art/escritorio/{name}_original.png')
        assert scene.icon_art.icons[name].get_abs_parent() is source
    firefox = next(icon for icon in scene.icons if icon.key == 'firefox')
    assert firefox.target is None
    assert firefox.rect in scene.tilemap.tiles_in('platforms', firefox.rect)
    scene._open(firefox)
    assert game.scenes.top.lines == game.assets.dialog('icon_soon')
    pygame.quit()
