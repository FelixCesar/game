"""La carga muestra trabajo real y no sustituye partidas antes de completarse."""

import copy

import pygame
import pytest

from general.core import save
from general.core.game import Game
from general.scenes.base_scene import Scene
from general.scenes.loading_scene import LoadingScene
from general.scenes.title_scene import TitleScene


def finish_loading(game) -> None:
    """Completa carga y, si aparece, deja terminar la apertura sin saltarla."""
    from niveles._00_inicio.cinematicas.opening_scene import OpeningScene, DURATION
    for _ in range(128):
        scene = game.scenes.top
        if not isinstance(scene, LoadingScene) or scene.error:
            break
        game.tick()
    else:
        raise AssertionError("La carga no terminó")
    if isinstance(game.scenes.top, OpeningScene):
        game.input.update([])
        for _ in range(round(DURATION * 60)):
            game.scenes.update(1 / 60)


def test_progress_counts_only_completed_work_and_has_no_delay() -> None:
    game = Game()
    game.scenes.push(TitleScene(game))
    loading = LoadingScene(game, "level1")
    ready = Scene(game)
    loading.ready = ready
    performed = []
    loading.jobs = [("Preparando", lambda i=i: performed.append(i)) for i in range(3)]
    game.scenes.push(loading)
    game.tick()
    assert performed == [] and loading.completed == 0
    game.tick()
    assert performed == [0, 1, 2]
    assert loading.completed == 3
    assert game.scenes.top is ready
    pygame.quit()


def test_cancel_and_close_do_not_write_new_progress() -> None:
    game = Game()
    assert save.write(game.save)
    previous = copy.deepcopy(game.save)
    previous_file = save.save_path().read_bytes()
    game.scenes.push(TitleScene(game))
    loading = LoadingScene(game, "level1", candidate=previous | {"character": "mujer"})
    game.scenes.push(loading)
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    game.tick()
    assert isinstance(game.scenes.top, TitleScene)
    assert game.save == previous and save.save_path().read_bytes() == previous_file
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=pygame.K_ESCAPE))
    game.tick()
    loading = LoadingScene(game, "level1", candidate=previous | {"character": "mujer"})
    loading.shown = True
    performed = []
    loading.jobs = [("Preparando", lambda: performed.append(True))]
    game.scenes.push(loading)
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    game.tick()
    assert not game.running and performed == []
    assert game.save == previous and save.save_path().read_bytes() == previous_file
    pygame.quit()


def test_failed_resource_keeps_previous_progress(monkeypatch) -> None:
    game = Game()
    assert save.write(game.save)
    previous = copy.deepcopy(game.save)
    previous_file = save.save_path().read_bytes()
    game.scenes.push(TitleScene(game))
    loading = LoadingScene(game, "level1", candidate=previous | {"character": "mujer"})
    game.scenes.push(loading)

    def fail(path):
        raise OSError("Fallo de recurso simulado")

    monkeypatch.setattr(game.assets, "image", fail)
    # No depende del dibujo para forzar el fallo de preparación.
    loading.draw(game.surface)
    loading.update(0)
    assert loading.error and loading.completed == 0
    assert game.save == previous and save.save_path().read_bytes() == previous_file
    pygame.quit()


@pytest.mark.parametrize("event_type", (pygame.QUIT, pygame.KEYDOWN, pygame.JOYBUTTONDOWN))
def test_close_arriving_during_work_prevents_final_commit(event_type) -> None:
    game = Game()
    assert save.write(game.save)
    previous = copy.deepcopy(game.save)
    previous_file = save.save_path().read_bytes()
    game.scenes.push(TitleScene(game))
    loading = LoadingScene(game, "level1", candidate=previous | {"character": "mujer"})
    loading.ready = Scene(game)

    def close_during_work():
        fields = {"key": pygame.K_ESCAPE} if event_type == pygame.KEYDOWN else {}
        if event_type == pygame.JOYBUTTONDOWN:
            fields = {"button": 7}
        pygame.event.post(pygame.event.Event(event_type, **fields))

    loading.jobs = [("Preparando", close_during_work)]
    game.scenes.push(loading)
    game.tick()
    game.tick()
    assert game.scenes.top is loading
    assert game.save == previous and save.save_path().read_bytes() == previous_file
    game.tick()
    if event_type == pygame.QUIT:
        assert not game.running
    else:
        assert isinstance(game.scenes.top, TitleScene)
    assert game.save == previous and save.save_path().read_bytes() == previous_file
    pygame.quit()


def test_presentation_warmup_does_not_replace_the_visible_frame():
    game = Game()
    loading = LoadingScene(game, 'level1')
    calls = []
    class Ready(Scene):
        def draw_presentation(self, surface):
            calls.append(surface.get_size())
            surface.fill((251, 13, 191))
            return True
    loading.ready = Ready(game)
    game.presentation.fill((31, 73, 119))
    before = pygame.image.tobytes(game.presentation, 'RGB')
    loading._prepare_presentation()
    assert calls == [game.presentation.get_size()]
    assert pygame.image.tobytes(game.presentation, 'RGB') == before
    pygame.quit()


def test_fallback_warmup_prepares_logical_draw_without_showing_the_level():
    game = Game()
    loading = LoadingScene(game, 'level1')
    calls = []
    class Ready(Scene):
        def draw_presentation(self, surface):
            return False
        def draw(self, surface):
            calls.append(surface.get_size())
            surface.fill('magenta')
    loading.ready = Ready(game)
    game.presentation.fill((31, 73, 119))
    before = pygame.image.tobytes(game.presentation, 'RGB')
    loading._prepare_presentation()
    assert calls == [game.surface.get_size()]
    assert pygame.image.tobytes(game.presentation, 'RGB') == before
    pygame.quit()
