import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.loading_scene import LoadingScene
from general.scenes.title_scene import TitleScene


def test_boot_prepares_menu_shows_completion_and_keeps_save():
    game = Game()
    assert save.write(game.save)
    previous = copy.deepcopy(game.save)
    previous_file = save.save_path().read_bytes()
    loading = LoadingScene(game, 'menu')
    game.scenes.push(loading)
    game.tick()
    assert loading.completed == 0
    for _ in range(128):
        game.input.update([])
        loading.update(.02)
        loading.draw(game.surface)
    assert game.scenes.top is loading and loading.completed == len(loading.jobs)
    loading.update(LoadingScene.ARRANQUE_DURACION)
    assert isinstance(game.scenes.top, TitleScene)
    assert loading.completed == len(loading.jobs) and loading.complete_shown
    assert loading.ready.backdrop is not None
    assert game.save == previous and save.save_path().read_bytes() == previous_file
    pygame.quit()


@pytest.mark.parametrize('level_id', ('menu', 'level1'))
def test_first_boot_frame_does_not_load_background_in_draw(monkeypatch, level_id):
    game = Game()
    loading = LoadingScene(game, level_id)
    def unexpected_image(path):
        raise AssertionError('El dibujo no debe cargar recursos antes de mostrar progreso')
    monkeypatch.setattr(game.assets, 'image', unexpected_image)
    loading.draw(game.surface)
    assert loading.draw_presentation(game.presentation)
    assert loading.completed == 0
    pygame.quit()


def test_boot_failure_can_retry_and_escape_closes_without_writing():
    game = Game()
    assert save.write(game.save)
    previous = save.save_path().read_bytes()
    loading = LoadingScene(game, 'menu')
    game.scenes.push(loading)
    attempts = []
    def fail_once():
        attempts.append(True)
        if len(attempts) == 1:
            raise OSError('Fallo simulado')
        loading.ready = TitleScene(game)
    loading.jobs = [('Preparando menu', fail_once)]
    game.tick()
    game.tick()
    assert loading.error and loading.completed == 0
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    loading.update(0)
    assert not loading.error
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])
    loading.update(0)
    assert loading.completed == 1 and game.scenes.top is loading
    loading.draw(game.surface)
    loading.update(LoadingScene.ARRANQUE_DURACION)
    assert isinstance(game.scenes.top, TitleScene)
    closing = LoadingScene(game, 'menu')
    game.scenes.replace(closing)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    closing.update(0)
    assert game.scenes.empty
    assert save.save_path().read_bytes() == previous
    pygame.quit()


@pytest.mark.parametrize('reduced', (False, True))
def test_loading_animation_respects_reduced_effects(reduced):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    loading = LoadingScene(game, 'menu')
    loading.update(.4)
    assert loading.time == (0 if reduced else .4)
    pygame.quit()


@pytest.mark.parametrize('reduced', (False, True))
def test_boot_waits_ten_seconds_and_still_processes_input(reduced):
    game = Game()
    game.save['options']['reduce_effects'] = reduced
    loading = LoadingScene(game, 'menu')
    loading.ready = TitleScene(game)
    loading.jobs = [('Preparando', lambda: None)]
    game.scenes.push(loading)
    loading.draw(game.surface)
    loading.update(0)
    loading.draw(game.surface)
    loading.update(9.99)
    assert game.scenes.top is loading
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    loading.update(0)
    assert game.scenes.top is loading
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])
    loading.update(.01)
    assert game.scenes.top is loading.ready
    pygame.quit()


def test_boot_never_enters_menu_before_real_work_finishes():
    game = Game()
    loading = LoadingScene(game, 'menu')
    game.scenes.push(loading)
    loading.draw(game.surface)
    def fail():
        raise OSError('Fallo')
    loading.jobs = [('Preparando', fail)]
    loading.update(11)
    assert loading.error and game.scenes.top is loading
    pygame.quit()


def test_escape_can_close_during_boot_presentation():
    game = Game()
    loading = LoadingScene(game, 'menu')
    game.scenes.push(loading)
    loading.draw(game.surface)
    loading.update(5)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    loading.update(0)
    assert game.scenes.empty
    pygame.quit()
