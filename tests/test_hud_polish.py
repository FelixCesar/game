import pygame
import pytest

import settings as s
from general.core.assets import Assets
from general.ui.hud import Hud


def test_stability_overflow_does_not_paint_other_widgets():
    pygame.init()
    hud = Hud(Assets())
    surface = pygame.Surface((145, 29))
    surface.fill('black')
    hud.draw(surface, 5, 0, 3, s.ESTABILIDAD_MAXIMO * 2)
    assert surface.get_at((100, 16)) != pygame.Color(s.COLOR_FALLO_CIAN)
    pygame.quit()


def test_equipped_slot_has_a_symbol_and_low_stability_changes_more_than_color():
    pygame.init()
    hud = Hud(Assets())
    normal = pygame.Surface((145, 29))
    critical = normal.copy()
    normal.fill('black')
    critical.fill('black')
    hud.draw(normal, 5, 0, 3, s.ESTABILIDAD_MAXIMO, 'Clip')
    hud.draw(critical, 1, 0, 3, 0, 'Clip')
    slot = pygame.Rect(69, 11, 10, 10)
    assert len(set(pygame.image.tobytes(normal.subsurface(slot), 'RGB')[i:i+3]
                   for i in range(0, slot.w * slot.h * 3, 3))) > 1
    assert pygame.image.tobytes(normal.subsurface(slot), 'RGB') != pygame.image.tobytes(critical.subsurface(slot), 'RGB')
    pygame.quit()


@pytest.mark.parametrize('size', [(145, 29), (480, 270)])
def test_hud_does_not_cover_world_below_its_existing_height(size):
    pygame.init()
    hud = Hud(Assets())
    surface = pygame.Surface(size, pygame.SRCALPHA)
    for hp, stability in ((5, None), (2, 15), (0, -10)):
        surface.fill((0, 0, 0, 0))
        hud.draw(surface, hp, 3, 3, stability, 'Clip' if stability is not None else None)
        assert surface.get_bounding_rect().bottom <= 29
    pygame.quit()


def test_bloc_preserves_shared_critical_symbol():
    from general.core.game import Game
    from general.scenes.level_scene import LevelScene

    game = Game()
    level = LevelScene(game, 'notepad')
    level.player.unlock('clip')
    level.player.stability.value = 0
    assert level.draw_presentation(game.presentation)
    expected = pygame.Surface((145, 29), pygame.SRCALPHA)
    level.hud.draw(expected, level.player.hp, level.fragments_collected, level.fragments_total, 0, 'Clip')
    slot = pygame.Rect(69, 11, 10, 10)
    factor = game.presentation.get_width() // 480
    actual = pygame.Rect((slot.x + 4) * factor, (slot.y + 40) * factor, slot.w * factor, slot.h * factor)
    enlarged = pygame.transform.scale(expected.subsurface(slot), actual.size)
    assert pygame.image.tobytes(game.presentation.subsurface(actual), 'RGB') == pygame.image.tobytes(enlarged, 'RGB')
    pygame.quit()
