"""Elegir protagonista no debe perder progreso ni reducir el arte a 32 × 32."""

import copy
import json

import pygame

from general.core import save
from general.core.game import Game
from general.scenes.character_scene import CharacterScene
from general.scenes.level_scene import LevelScene
from general.scenes.title_scene import TitleScene
from general.scenes.loading_scene import LoadingScene
from test_loading import finish_loading


def press(game, key):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.tick()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))
    game.tick()


def test_choose_woman_continue_and_restart_keep_choice() -> None:
    game = Game()
    title = TitleScene(game)
    game.scenes.push(title)
    assert title.menu.options == ("Nueva partida", "Opciones", "Créditos", "Salir")
    press(game, pygame.K_RETURN)
    assert isinstance(game.scenes.top, CharacterScene)
    press(game, pygame.K_RIGHT)
    press(game, pygame.K_RETURN)
    finish_loading(game)
    assert isinstance(game.scenes.top, LevelScene)
    assert game.save["character"] == "mujer"
    assert save.load()["character"] == "mujer"
    assert game.scenes.top.pradera_art.character == "mujer"
    game.scenes.top.restart()
    game.tick()
    assert game.scenes.top.pradera_art.character == "mujer"
    game = Game()
    title = TitleScene(game)
    game.scenes.push(title)
    assert title.menu.options[0] == "Continuar"
    press(game, pygame.K_RETURN)
    finish_loading(game)
    assert isinstance(game.scenes.top, LevelScene)
    assert game.scenes.top.pradera_art.character == "mujer"
    pygame.quit()


def test_replacing_requires_confirmation_and_preserves_options() -> None:
    game = Game()
    game.save["started"] = True
    game.save["level"] = "level2"
    game.save["fragments"] = ["level1:f1"]
    game.save["options"]["reduce_effects"] = True
    assert save.write(game.save)
    previous = copy.deepcopy(game.save)
    previous_file = save.save_path().read_bytes()
    title = TitleScene(game)
    game.scenes.push(title)
    title._select("Nueva partida")
    press(game, pygame.K_RETURN)
    selector = game.scenes.top
    assert selector.confirming
    assert game.save == previous
    press(game, pygame.K_RETURN)  # Cancelar es la opción segura por defecto.
    assert not selector.confirming
    assert save.save_path().read_bytes() == previous_file
    press(game, pygame.K_ESCAPE)
    assert game.scenes.top is title
    assert game.save == previous
    title._select("Nueva partida")
    press(game, pygame.K_RETURN)
    press(game, pygame.K_DOWN)
    press(game, pygame.K_RETURN)
    finish_loading(game)
    assert isinstance(game.scenes.top, LevelScene)
    assert game.save["level"] == "level1" and game.save["fragments"] == []
    assert game.save["options"] == previous["options"]
    pygame.quit()


def test_failed_write_keeps_previous_progress(monkeypatch) -> None:
    game = Game()
    game.save["started"] = True
    game.save["level"] = "level2"
    assert save.write(game.save)
    previous = copy.deepcopy(game.save)
    previous_file = save.save_path().read_bytes()
    selector = CharacterScene(game, replace_existing=True)
    game.scenes.push(selector)
    monkeypatch.setattr(save, "write", lambda data: False)
    press(game, pygame.K_RETURN)
    press(game, pygame.K_DOWN)
    press(game, pygame.K_RETURN)
    finish_loading(game)
    assert isinstance(game.scenes.top, LoadingScene)
    assert game.save == previous
    assert save.save_path().read_bytes() == previous_file
    assert game.scenes.top.error
    press(game, pygame.K_ESCAPE)
    assert game.scenes.top is selector
    pygame.quit()


def test_old_save_uses_man_and_invalid_character_is_rejected(tmp_path) -> None:
    path = tmp_path / "old.json"
    path.write_text(json.dumps({"level": "level2"}), encoding="utf-8")
    loaded = save.load(path)
    assert loaded["character"] == "hombre" and loaded["started"] is True
    path.write_text(json.dumps({"level": "level1", "character": "invalid"}), encoding="utf-8")
    assert save.load(path)["character"] == "hombre"
    path.write_text("{broken", encoding="utf-8")
    assert save.load(path)["started"] is False


def test_options_only_save_does_not_offer_continue() -> None:
    game = Game()
    game.save["options"]["reduce_effects"] = True
    assert save.write(game.save)
    game = Game()
    assert "Continuar" not in TitleScene(game).menu.options
    pygame.quit()


def test_controller_confirm_opens_selection() -> None:
    game = Game()
    game.scenes.push(TitleScene(game))
    pygame.event.post(pygame.event.Event(pygame.JOYBUTTONDOWN, button=0))
    game.tick()
    assert isinstance(game.scenes.top, CharacterScene)
    pygame.event.post(pygame.event.Event(pygame.JOYBUTTONUP, button=0))
    game.tick()
    pygame.quit()
