"""Pruebas del núcleo: timer, input, pila de escenas y menú principal."""

import pygame
from pygame.event import Event

from general.core.game import Game
from general.core.input import Input
from general.core.scene_manager import SceneManager
from general.core.timer import Timer
from general.scenes.base_scene import Scene
from general.scenes.title_scene import TitleScene


def key(kind: int, k: int) -> Event:
    return Event(kind, key=k)


def test_timer_counts_down_and_clamps() -> None:
    t = Timer(0.3)
    t.start()
    t.update(0.2)
    assert t.active
    t.update(0.2)
    assert not t.active and t.remaining == 0.0


def test_input_edges_and_shared_keys() -> None:
    inp = Input()
    inp.update([key(pygame.KEYDOWN, pygame.K_LEFT)])
    assert inp.pressed("left") and inp.held("left") and inp.axis_x() == -1
    # A y ← son la misma acción: soltar una no suelta la acción
    inp.update([key(pygame.KEYDOWN, pygame.K_a), key(pygame.KEYUP, pygame.K_LEFT)])
    assert inp.held("left") and not inp.pressed("left") and not inp.released("left")
    inp.update([key(pygame.KEYUP, pygame.K_a)])
    assert inp.released("left") and not inp.held("left")


def test_input_tap_within_one_frame_counts() -> None:
    inp = Input()
    inp.update([key(pygame.KEYDOWN, pygame.K_SPACE), key(pygame.KEYUP, pygame.K_SPACE)])
    assert inp.pressed("jump") and inp.released("jump") and not inp.held("jump")


class Recorder(Scene):
    def __init__(self, name: str, log: list[str], transparent: bool = False) -> None:
        super().__init__(None)
        self.name, self.log, self.transparent = name, log, transparent

    def draw(self, surface) -> None:
        self.log.append(self.name)


def test_scene_stack_draws_from_last_opaque() -> None:
    log: list[str] = []
    sm = SceneManager()
    sm.push(Recorder("a", log))
    sm.push(Recorder("b", log))
    sm.push(Recorder("pause", log, transparent=True))
    sm.draw(None)
    assert log == ["b", "pause"]
    sm.pop()
    sm.replace(Recorder("c", log))
    log.clear()
    sm.draw(None)
    assert log == ["c"]


def test_title_menu_exit_closes_game() -> None:
    game = Game()
    game.scenes.push(TitleScene(game))
    for k in (pygame.K_DOWN, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN):
        pygame.event.post(key(pygame.KEYDOWN, k))
        game.tick()
        pygame.event.post(key(pygame.KEYUP, k))
    assert not game.running
    pygame.quit()
