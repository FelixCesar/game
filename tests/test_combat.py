"""Combate, vida, enemigos, guardado y flujo de pausa / muerte / checkpoint."""

import json

import pygame
from pygame.event import Event

import settings as s
from general.core import save
from general.core.game import Game
from niveles._02_castillo.enemigos.missing_guard import MissingGuard
from niveles._01_pradera.enemigos.slime import Slime
from general.entities.player import Player, PlayerState
from general.scenes.death_scene import DeathScene
from general.scenes.level_scene import LevelScene
from general.scenes.pause_scene import PauseScene
from general.scenes.title_scene import TitleScene
from test_player_physics import FLAT, FLOOR_TOP, T, make_map, standing_player, step


def test_sword_hits_enemy_in_front_once_per_swing() -> None:
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    guard = MissingGuard(player.rect.right + 2, FLOOR_TOP - 14, {})
    inp.press("attack")
    step(player, inp, tilemap)
    sword = player.sword_rect()
    assert sword and sword.colliderect(guard.rect)
    assert guard.hp == s.GUARDIA_VIDA  # el daño lo aplica LevelScene; aquí solo la hitbox


def test_combo_of_three_then_cooldown() -> None:
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    steps = []
    for _ in range(4):
        inp.press("attack")
        step(player, inp, tilemap)
        steps.append(player.attack.active)
        step(player, inp, tilemap, 8)  # 0.13 s: termina el tajo, sigue dentro de la ventana
    assert steps == [True, True, True, False]


def test_damage_knockback_invincibility_and_death() -> None:
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    assert player.take_damage(1, source_x=player.rect.centerx + 20)
    assert player.hp == s.VIDA_MAXIMA - 1 and player.vel.x < 0  # empujado lejos de la fuente
    assert not player.take_damage(1, source_x=0)  # invencible
    step(player, inp, tilemap, 70)  # > 1 s
    player.hp = 1
    assert player.take_damage(1, source_x=0)
    step(player, inp, tilemap)
    assert player.dead and player.state is PlayerState.DEAD


def test_slime_turns_at_ledge() -> None:
    tilemap = make_map(["." * 20] * 9 + ["######" + "." * 14])
    slime = Slime(3 * T, FLOOR_TOP - 10, {"patrol_min": 0, "patrol_max": 999})
    player = Player((18 * T, 0))
    for _ in range(600):
        slime.update(1 / 60, player, tilemap)
        assert slime.rect.right <= 6 * T and slime.rect.bottom == FLOOR_TOP


def test_guard_charges_when_player_is_close() -> None:
    tilemap = make_map(FLAT)
    guard = MissingGuard(10 * T, FLOOR_TOP - 14, {})
    player = Player((7 * T, FLOOR_TOP - 14))
    guard.update(1 / 60, player, tilemap)
    assert guard.charge.active and guard.facing == -1


def test_save_round_trip_and_corrupt_file(tmp_path) -> None:
    path = tmp_path / "save.json"
    data = save.load(path)
    data["fragments"].append("test:f1")
    save.write(data, path)
    assert save.load(path)["fragments"] == ["test:f1"]
    path.write_text("{roto", encoding="utf-8")
    assert save.load(path) == save.DEFAULTS
    assert save.load(path)["fragments"] is not save.DEFAULTS["fragments"]


def press(game: Game, key: int, frames: int = 1) -> None:
    pygame.event.post(Event(pygame.KEYDOWN, key=key))
    game.tick()
    pygame.event.post(Event(pygame.KEYUP, key=key))
    for _ in range(frames):
        game.tick()


def start_level() -> tuple[Game, LevelScene]:
    game = Game()
    game.scenes.push(TitleScene(game))
    level = LevelScene(game, "test")
    game.scenes.push(level)
    return game, level


def test_pause_menu_exit_to_title() -> None:
    game, _ = start_level()
    press(game, pygame.K_ESCAPE)
    assert isinstance(game.scenes.top, PauseScene)
    for _ in range(3):
        press(game, pygame.K_DOWN)
    press(game, pygame.K_RETURN)
    assert isinstance(game.scenes.top, TitleScene)
    pygame.quit()


def test_death_shows_error_window_and_retry_restores_life() -> None:
    game, level = start_level()
    level.player.hp = 1
    level._hurt(1, 0)
    for _ in range(int(s.MUERTE_ESPERA * 60) + 5):
        game.tick()
    assert isinstance(game.scenes.top, DeathScene)
    press(game, pygame.K_RETURN)
    assert game.scenes.top is level and level.player.hp == s.VIDA_MAXIMA
    pygame.quit()


def test_checkpoint_saves_and_becomes_respawn_point() -> None:
    game, level = start_level()
    cp = level.checkpoints[0]
    level.player.pos.update(cp.respawn_point)
    level.player.rect.topleft = cp.rect.topleft
    level.player.hp = 2
    game.tick()
    assert cp.active and level.player.hp == s.VIDA_MAXIMA
    assert json.loads(save.save_path().read_text(encoding="utf-8"))["level"] == "test"
    level.retry()
    assert level.player.rect.bottom == cp.rect.bottom
    pygame.quit()


def test_fragment_pickup_counts_and_stays_collected() -> None:
    game, level = start_level()
    fragment = next(p for p in level.pickups if p.kind == "fragment")
    level.player.pos.update(fragment.rect.topleft)
    level.player.rect.topleft = fragment.rect.topleft
    game.tick()
    assert level.fragments_collected == 1
    level.restart()
    assert fragment.pickup_id not in {p.pickup_id for p in level.pickups}
    pygame.quit()
