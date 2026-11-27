"""Cuarta pared, secuencia de crash y escritorio."""

import getpass
import os

import pygame
import pytest
from PIL import Image, ImageGrab
from pygame.event import Event

import settings as s
from general.core.game import Game
from general.meta import fourth_wall
from niveles._05_escritorio.cinematicas import crash_scene
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.dialog_scene import DialogScene
from general.scenes.level_scene import LevelScene
from general.scenes.title_scene import TitleScene
from test_player_physics import FakeInput, step

SIZE = (s.ANCHO_INTERNO, s.ALTO_INTERNO)


class FakeGame:
    def __init__(self, capture: bool) -> None:
        self.capture = capture

    def option(self, key: str) -> bool:
        return self.capture if key == "desktop_capture" else True


def test_capture_never_runs_when_disabled(monkeypatch) -> None:
    def forbidden():
        raise AssertionError("no debe capturar la pantalla si la opción está apagada")

    monkeypatch.setattr(ImageGrab, "grab", forbidden)
    assert fourth_wall.desktop_background(FakeGame(capture=False)).get_size() == SIZE


def test_capture_falls_back_and_scales(monkeypatch) -> None:
    def broken():
        raise OSError("sin permisos")

    monkeypatch.setattr(ImageGrab, "grab", broken)
    assert fourth_wall.desktop_background(FakeGame(capture=True)).get_size() == SIZE
    monkeypatch.setattr(ImageGrab, "grab", lambda: Image.new("RGB", (1920, 1080), "red"))
    shot = fourth_wall.desktop_background(FakeGame(capture=True))
    assert shot.get_size() == SIZE and shot.get_at((10, 10))[:3] == (255, 0, 0)


def test_username_fallback_and_trim(monkeypatch) -> None:
    def no_login():
        raise OSError

    monkeypatch.setattr(os, "getlogin", no_login)
    monkeypatch.setattr(getpass, "getuser", lambda: "")
    assert fourth_wall.get_username() == "Jugador"
    monkeypatch.setattr(os, "getlogin", lambda: "un_nombre_de_usuario_larguisimo\n")
    assert fourth_wall.get_username() == "un_nombre_de_usu"


def tick_until(game: Game, condition, max_frames: int = 600) -> None:
    for _ in range(max_frames):
        if condition():
            return
        game.tick()
    raise AssertionError("la condición no se cumplió a tiempo")


def press(game: Game, key: int) -> None:
    pygame.event.post(Event(pygame.KEYDOWN, key=key))
    game.tick()
    pygame.event.post(Event(pygame.KEYUP, key=key))
    game.tick()


@pytest.mark.parametrize("fourth_wall_on", [True, False])
def test_crash_sequence_lands_on_desktop(monkeypatch, fourth_wall_on: bool) -> None:
    monkeypatch.setattr(crash_scene, "get_username", lambda: "Ana")
    game = Game()
    game.save["options"]["fourth_wall"] = fourth_wall_on
    game.scenes.push(TitleScene(game))
    frozen = pygame.Surface(SIZE)
    frozen.fill(s.COLOR_CIELO)
    crash = CrashScene(game, frozen)
    game.scenes.push(crash)
    assert crash.hello == ("¿Hola, Ana?" if fourth_wall_on else "¿Hola?")
    tick_until(game, lambda: crash.step == "window")
    press(game, pygame.K_RIGHT)  # "Esperar" también sigue la secuencia
    press(game, pygame.K_RETURN)
    assert crash.step in ("shatter", "fall")
    tick_until(game, lambda: crash.step == "hello")
    assert crash.pix_pos.y + s.TAMANO_BALDOSA == 16 * s.TAMANO_BALDOSA  # sobre la barra de tareas
    press(game, pygame.K_RETURN)
    assert isinstance(game.scenes.top, (DesktopScene, DialogScene))
    assert game.save["level"] == "desktop"
    pygame.quit()


def desktop() -> tuple[Game, DesktopScene]:
    game = Game()
    game.save["flags"].append("desktop_intro")  # sin el diálogo de bienvenida
    game.scenes.push(TitleScene(game))
    scene = DesktopScene(game)
    game.scenes.push(scene)
    return game, scene


def stand_on(game: Game, scene: DesktopScene, key: str) -> None:
    icon = next(i for i in scene.icons if i.key == key)
    scene.player.rect.midbottom = icon.rect.midtop
    scene.player.pos.update(scene.player.rect.topleft)
    game.tick()


def test_desktop_notepad_open_and_chrome_locked() -> None:
    game, scene = desktop()
    stand_on(game, scene, "chrome")
    press(game, pygame.K_UP)
    assert game.scenes.top.lines == game.assets.dialog("chrome_locked")
    game.scenes.pop()
    assert scene._guide_target().key == "notepad"
    game.save["flags"].append("notepad_done")
    assert not scene._locked(next(i for i in scene.icons if i.key == "chrome"))
    stand_on(game, scene, "notepad")
    press(game, pygame.K_UP)
    from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
    assert isinstance(game.scenes.top, NotepadCinematicScene)
    game.input.update([])
    game.scenes.update(NotepadCinematicScene.ENTRY_DURATION)
    top = game.scenes.top
    assert isinstance(top, LevelScene) and top.level_id == "notepad"
    assert len(game.scenes._stack) == 2  # [menú, nivel]: el escritorio se reemplazó
    pygame.quit()


def test_notepad_icon_reachable_from_taskbar() -> None:
    game, scene = desktop()
    player, inp = scene.player, FakeInput()
    notepad = next(i for i in scene.icons if i.key == "notepad")
    player.pos.update(notepad.rect.right + 24, player.pos.y)  # en la barra, a la derecha del ícono
    step(player, inp, scene.tilemap, 10)
    inp.press("left")
    inp.press("jump")
    for _ in range(90):
        if player.rect.centerx <= notepad.rect.centerx:
            inp.release("left")
        step(player, inp, scene.tilemap)
    assert player.on_ground and player.rect.bottom == notepad.rect.top
    assert notepad.under(player.rect)
    pygame.quit()


def test_title_continues_on_desktop() -> None:
    from test_loading import finish_loading

    game = Game()
    game.save["level"] = "desktop"
    game.save["flags"].append("desktop_intro")
    game.scenes.push(TitleScene(game))
    press(game, pygame.K_RETURN)
    finish_loading(game)
    assert isinstance(game.scenes.top, DesktopScene)
    pygame.quit()
