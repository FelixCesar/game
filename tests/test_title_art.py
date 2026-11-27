import pygame
import pytest

from general.core.game import Game
from general.scenes.title_scene import TitleScene


@pytest.mark.parametrize('continued', (False, True))
def test_title_options_remain_readable_and_navigable(continued):
    game = Game()
    game.save['started'] = continued
    title = TitleScene(game)
    assert ('Continuar' in title.menu.options) is continued
    original = title.menu.options[title.menu.index]
    assert title.draw_presentation(game.presentation)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)])
    title.update(1/60)
    assert title.menu.options[title.menu.index] != original
    assert title.draw_presentation(game.presentation)
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_DOWN),
                       pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)])
    title.update(1/60)
    assert title.menu.options[title.menu.index] == original
    pygame.quit()


def test_title_reduced_effects_do_not_animate():
    game = Game()
    game.save['options']['reduce_effects'] = True
    title = TitleScene(game)
    title.draw_presentation(game.presentation)
    before = pygame.image.tobytes(game.presentation, 'RGB')
    title.update(.8)
    title.draw_presentation(game.presentation)
    assert before == pygame.image.tobytes(game.presentation, 'RGB')
    pygame.quit()
