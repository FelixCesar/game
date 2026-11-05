"""Acto 2 de la demo: Bloc de Notas, Sin Conexión, Dinosaurio, créditos y el recorrido completo."""

import random

import pygame
from pygame.event import Event

import settings as s
from src.core import save
from src.core.game import Game
from src.entities.bosses.chrome_dino import ChromeDino
from src.entities.enemies.cactus import Cactus
from src.entities.enemies.pterodactyl import Pterodactyl
from src.entities.player import Player
from src.scenes.credits_scene import CreditsScene
from src.scenes.crash_scene import CrashScene
from src.scenes.desktop_scene import DesktopScene
from src.scenes.dialog_scene import DialogScene
from src.scenes.level_scene import LevelScene
from src.scenes.offline_scene import OfflineScene
from src.scenes.title_scene import TitleScene
from src.world.level_loader import build_entities
from src.world.tilemap import Tilemap
from test_player_physics import FLAT, FLOOR_TOP, FakeInput, T, make_map, step

DT = 1 / 60


def start(level_id: str) -> tuple[Game, LevelScene]:
    game = Game()
    game.scenes.push(TitleScene(game))
    level = OfflineScene(game) if level_id == "offline" else LevelScene(game, level_id)
    game.scenes.push(level)
    return game, level


def hit(level: LevelScene, target) -> None:
    """Un tajo de espada que toca `target`."""
    level.player.hit_ids.clear()
    level.player.sword_rect = lambda: target.rect.copy()
    level._puzzles()
    del level.player.sword_rect


def teleport(level: LevelScene, rect: pygame.Rect) -> None:
    level.player.rect.midbottom = rect.midbottom
    level.player.pos.update(level.player.rect.topleft)


def close_dialogs(game: Game) -> None:
    while isinstance(game.scenes.top, DialogScene):
        game.scenes.top.update(0)  # sin input no avanza: se cierra a mano
        game.scenes.pop()


# --- Bloc de Notas ---


def test_notepad_map() -> None:
    pygame.display.set_mode((1, 1))
    tilemap = Tilemap.from_tmx(s.MAPS_DIR / "notepad.tmx")
    e = build_entities(tilemap, "notepad", set())
    assert "".join(k.letter for k in e.letter_keys) == "GUARDAR"
    assert len([p for p in e.pickups if p.kind == "fragment"]) == s.FRAGMENTS_PER_LEVEL
    assert e.exits[0].target == "desktop" and len(e.chasers) == 1


def test_guardar_wrong_letter_resets_and_right_order_opens_exit() -> None:
    game, level = start("notepad")
    keys = level.letter_keys
    hit(level, keys[0])
    hit(level, keys[2])  # se salta la U
    assert level.next_letter == 0 and not any(k.lit for k in keys)
    for key in keys:
        hit(level, key)
    assert level.word_done and "notepad_done" in game.save["flags"]
    teleport(level, level.exits[0].rect)
    game.tick()
    # debajo puede estar el diálogo de bienvenida del escritorio (primera visita)
    assert isinstance(game.scenes._stack[1], DesktopScene) and game.save["level"] == "desktop"
    pygame.quit()


def test_chaser_erases_lines_and_pushes_pix_up() -> None:
    game, level = start("notepad")
    chaser = level.chasers[0]
    level.player.rect.bottom = 50 * T  # por encima del Cursor de texto
    level._fire("start_chase")
    for _ in range(60 * 3):
        level._chase(DT)
    erased_row = int(chaser.start_y) // T
    assert not any(level.tilemap.layers["platforms"][erased_row])
    level.player.rect.top = round(chaser.y)
    hp = level.player.hp
    assert hp == s.MAX_HEARTS
    level._chase(DT)
    assert level.player.hp == hp - s.CHASER_DAMAGE and level.player.vel.y < 0
    pygame.quit()


def notepad_tilemap() -> Tilemap:
    pygame.display.set_mode((1, 1))
    return Tilemap.from_tmx(s.MAPS_DIR / "notepad.tmx")


def place(tilemap: Tilemap, col: float, row: int, clip: bool = False):
    player = Player((col * T, row * T - s.PLAYER_HITBOX[1]))
    if clip:
        player.unlock("clip")
    inp = FakeInput()
    step(player, inp, tilemap, 5)
    assert player.on_ground
    return player, inp


def test_notepad_struck_wall_needs_clip() -> None:
    tilemap = notepad_tilemap()
    for clip in (False, True):
        player, inp = place(tilemap, 10, 29, clip)
        inp.press("right")
        step(player, inp, tilemap, 10)
        inp.press("glitch")
        step(player, inp, tilemap, 60)
        assert (player.rect.left > 15 * T) == clip


def test_notepad_final_room_reachable() -> None:
    tilemap = notepad_tilemap()
    player, inp = place(tilemap, 21, 21)
    inp.press("right")
    for f in range(240):
        if f % 20 == 0 and player.on_ground:
            inp.press("jump")
        step(player, inp, tilemap)
        if player.on_ground and player.rect.bottom == 18 * T:
            break
    assert player.rect.bottom == 18 * T  # dentro de la sala de la contraseña


# --- Sin Conexión ---


def test_autoscroll_reaches_cactus_wall_in_about_a_minute() -> None:
    game, level = start("offline")
    game.debug["infinite_life"] = True
    level.player.unlock("clip")
    wall_x = 491 * T
    for frame in range(int(70 / DT)):
        game.input.update([])
        level.update(DT)
        close_dialogs(game)
        if level.player.rect.right >= wall_x - 1:
            break
    seconds = frame * DT
    assert 55 <= seconds <= 66, seconds
    assert level.autoscroll
    level.player._use_glitch(level.tilemap)
    for _ in range(90):
        game.input.update([])
        level.update(DT)
        close_dialogs(game)
    assert not level.autoscroll and level.player.rect.left > wall_x
    pygame.quit()


def test_dino_attacks_spawn_hazards_and_charge_stops_at_wall() -> None:
    tilemap = make_map(["#" + "." * 18 + "#"] * 9 + ["#" * 20])
    dino = ChromeDino(10 * T, FLOOR_TOP - 48, {})
    dino.activate()
    player = Player((3 * T, FLOOR_TOP - 14))
    for attack in ("roar", "jump", "charge"):
        dino.rng = random.Random()
        dino.rng.choice = lambda options, a=attack: a
        dino._set("idle")
        for _ in range(int(3 / DT)):
            dino.update(DT, player, tilemap)
            assert not tilemap.solids_in(dino.rect)
    kinds = {type(e) for e in dino.spawned}
    assert kinds == {Pterodactyl, Cactus}


def test_three_antennas_beat_dino_and_roll_credits() -> None:
    game, level = start("offline")
    arena = level.camera_locks[0]
    teleport(level, pygame.Rect(arena.x + 2 * T, 0, 10, 14 * T))
    game.input.update([])
    level.update(DT)
    close_dialogs(game)
    dino = level.bosses[0]
    assert dino.active
    for antenna in level.antennas:
        assert level._current_antenna() is antenna
        for _ in range(s.ANTENNA_HITS):
            hit(level, antenna)
    assert not dino.alive
    for _ in range(int((s.BOSS_BANNER_TIME + 0.5) / DT)):
        game.input.update([])
        if game.scenes.top is level:
            level.update(DT)
    assert isinstance(game.scenes.top, CreditsScene)
    assert "offline_done" in game.save["flags"]
    pygame.quit()


def test_credits_return_to_title() -> None:
    game = Game()
    game.scenes.push(TitleScene(game))
    credits = CreditsScene(game)
    game.scenes.push(credits)
    for _ in range(int(60 / DT)):
        if game.scenes.top is not credits:
            break
        game.input.update([])
        credits.update(DT)
    assert isinstance(game.scenes.top, TitleScene)
    pygame.quit()


# --- Recorrido completo de la demo (criterio de "terminado" de AGENTS.md) ---


def press(game: Game, key: int) -> None:
    pygame.event.post(Event(pygame.KEYDOWN, key=key))
    game.tick()
    pygame.event.post(Event(pygame.KEYUP, key=key))
    game.tick()


def skip_dialogs(game: Game) -> None:
    for _ in range(40):
        if not isinstance(game.scenes.top, DialogScene):
            return
        press(game, pygame.K_RETURN)


def run_demo_once() -> None:
    save.write(save.load(save.save_path()) | {"level": "level1", "flags": [], "glitches": []})
    game = Game()
    game.scenes.push(TitleScene(game))
    press(game, pygame.K_RETURN)  # Jugar
    level = game.scenes.top
    assert level.level_id == "level1"
    teleport(level, level.exits[0].rect)
    game.tick()
    level = game.scenes.top
    assert level.level_id == "level2"
    level._fire("unlock_clip")
    skip_dialogs(game)
    boss = level.bosses[0]
    boss.alive = False
    level._on_enemy_killed(boss)
    level.enemies.remove(boss)
    teleport(level, level.exits[0].rect)
    game.tick()
    crash = game.scenes.top
    assert isinstance(crash, CrashScene)
    for _ in range(int(s.CRASH_FREEZE_TIME / DT) + 10):
        game.tick()
    press(game, pygame.K_RETURN)
    for _ in range(400):
        if crash.step == "hello":
            break
        game.tick()
    press(game, pygame.K_RETURN)
    skip_dialogs(game)
    desktop = game.scenes.top
    assert isinstance(desktop, DesktopScene)
    for key in ("notepad", "chrome"):
        icon = next(i for i in desktop.icons if i.key == key)
        teleport(desktop, pygame.Rect(icon.rect.x, 0, T, icon.rect.top))
        press(game, pygame.K_UP)
        level = game.scenes.top
        assert isinstance(level, LevelScene), key
        if key == "notepad":
            for letter in level.letter_keys:
                hit(level, letter)
            teleport(level, level.exits[0].rect)
            game.tick()
            skip_dialogs(game)
            desktop = game.scenes.top
            assert isinstance(desktop, DesktopScene)
    assert isinstance(level, OfflineScene)
    teleport(level, pygame.Rect(level.camera_locks[0].x + 2 * T, 0, 10, 14 * T))
    game.tick()
    skip_dialogs(game)
    for antenna in level.antennas:
        for _ in range(s.ANTENNA_HITS):
            hit(level, antenna)
    for _ in range(int((s.BOSS_BANNER_TIME + 1) / DT)):
        if isinstance(game.scenes.top, CreditsScene):
            break
        game.tick()
    assert isinstance(game.scenes.top, CreditsScene)
    press(game, pygame.K_RETURN)
    assert isinstance(game.scenes.top, TitleScene)
    pygame.quit()


def test_full_demo_path_twice() -> None:
    run_demo_once()
    run_demo_once()
