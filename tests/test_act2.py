"""Acto 2 de la demo: Bloc de Notas, Sin Conexión, Dinosaurio, créditos y el recorrido completo."""
from general.core.resources import map_path

import random

import pygame
from pygame.event import Event

import settings as s
from general.core import save
from general.core.game import Game
from niveles._07_chrome.jefes.chrome_dino import ChromeDino
from niveles._07_chrome.enemigos.cactus import Cactus
from niveles._07_chrome.enemigos.pterodactyl import Pterodactyl
from general.entities.player import Player
from general.scenes.credits_scene import CreditsScene
from general.scenes.pause_scene import PauseScene
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from niveles._05_escritorio.escena import DesktopScene
from general.scenes.dialog_scene import DialogScene
from general.scenes.level_scene import LevelScene
from niveles._07_chrome.escena import OfflineScene
from niveles._07_chrome.cinematicas.offline_ending_scene import OfflineEndingScene
from general.scenes.title_scene import TitleScene
from general.scenes.character_scene import CharacterScene
from general.world.level_loader import build_entities
from general.world.tilemap import Tilemap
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
    tilemap = Tilemap.from_tmx(map_path('notepad.tmx'))
    e = build_entities(tilemap, "notepad", set())
    assert "".join(k.letter for k in e.letter_keys) == "GUARDAR"
    assert len([p for p in e.pickups if p.kind == "fragment"]) == s.FRAGMENTOS_POR_NIVEL
    assert e.exits[0].target == "desktop" and len(e.chasers) == 1


def test_guardar_wrong_letter_resets_and_right_order_opens_exit() -> None:
    game, level = start("notepad")
    keys = level.letter_keys
    hit(level, keys[0])
    hit(level, keys[2])  # se salta la U
    assert level.next_letter == 0 and not any(k.lit for k in keys)
    boss=level.bosses[0];boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
    for key in keys:
        hit(level, key)
    assert level.word_done and "notepad_done" in game.save["flags"]
    teleport(level, level.exits[0].rect)
    game.tick()
    from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
    assert isinstance(game.scenes.top, NotepadCinematicScene)
    game.input.update([])
    game.scenes.update(NotepadCinematicScene.SAVE_DURATION)
    assert game.scenes.top is level
    game.tick()
    assert isinstance(game.scenes.top, NotepadCinematicScene) and game.scenes.top.exiting
    game.scenes.update(NotepadCinematicScene.EXIT_DURATION)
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
    assert hp == s.VIDA_MAXIMA
    level._chase(DT)
    assert level.player.hp == hp - s.PERSEGUIDOR_DANO and level.player.vel.y < 0
    pygame.quit()


def notepad_tilemap() -> Tilemap:
    pygame.display.set_mode((1, 1))
    return Tilemap.from_tmx(map_path('notepad.tmx'))


def place(tilemap: Tilemap, col: float, row: int, clip: bool = False):
    player = Player((col * T, row * T - s.CAJA_COLISION_JUGADOR[1]))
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


def test_autoscroll_reaches_cactus_wall_in_about_ninety_seconds() -> None:
    game, level = start("offline")
    game.debug["infinite_life"] = True
    level.player.unlock("clip")
    wall_x = 735 * T
    for frame in range(int(100 / DT)):
        game.input.update([])
        level.update(DT)
        close_dialogs(game)
        if level.player.rect.right >= wall_x - 1:
            break
    seconds = frame * DT
    assert 85 <= seconds <= 96, seconds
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


def test_three_antennas_beat_dino_and_unlock_word() -> None:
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
        for _ in range(s.ANTENA_GOLPES):
            hit(level, antenna)
    assert not dino.alive
    for _ in range(int((OfflineEndingScene.EXIT_DURATION + 0.5) / DT)):
        game.input.update([])
        game.scenes.update(DT)
    close_dialogs(game)
    assert isinstance(game.scenes.top, DesktopScene)
    assert "offline_done" in game.save["flags"]
    word = next(icon for icon in game.scenes.top.icons if icon.key == 'word')
    assert not game.scenes.top._locked(word)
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


def run_demo_once(character: str) -> None:
    save.write(save.load(save.save_path()) | {
        "level": "level1", "flags": [], "glitches": [], "fragments": [], "started": False,
        "character": "hombre",
    })
    game = Game()
    game.scenes.push(TitleScene(game))
    press(game, pygame.K_RETURN)  # Nueva partida
    assert isinstance(game.scenes.top, CharacterScene)
    if character == "mujer":
        press(game, pygame.K_RIGHT)
    press(game, pygame.K_RETURN)  # Confirmar protagonista
    from test_loading import finish_loading

    finish_loading(game)
    level = game.scenes.top
    assert level.level_id == "level1"
    assert game.save["character"] == character and not any(game.debug.values())
    assert level.pradera_art.character == character
    teleport(level, level.exits[0].rect)
    game.tick()
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene
    assert isinstance(game.scenes.top, CastleEntryScene)
    game.input.update([])
    game.scenes.update(CastleEntryScene.DURATION)
    level = game.scenes.top
    assert level.level_id == "level2"
    assert game.save["character"] == character
    level._fire("unlock_clip")
    from niveles._02_castillo.cinematicas.clip_discovery_scene import ClipDiscoveryScene
    assert isinstance(game.scenes.top,ClipDiscoveryScene)
    game.scenes.update(ClipDiscoveryScene.ENTRY_DURATION)
    skip_dialogs(game)
    boss = level.bosses[0]
    boss.alive = False
    level._on_enemy_killed(boss)
    level.enemies.remove(boss)
    from niveles._02_castillo.cinematicas.guardian_defeat_scene import GuardianDefeatScene
    assert isinstance(game.scenes.top, GuardianDefeatScene)
    game.scenes.update(GuardianDefeatScene.DURATION)
    teleport(level, level.exits[0].rect)
    game.tick()
    # Los nuevos retos tienen sus propias pruebas; aquí se verifica la conexión entre escenas.
    skip_dialogs(game)
    from general.scenes.campaign_scene import CampaignScene
    from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
    for expected in ('missing', 'sandbox'):
        if isinstance(game.scenes.top,BackstageCinematicScene):
            game.scenes.update(game.scenes.top.duration)
        extension = game.scenes.top
        assert isinstance(extension, CampaignScene) and extension.level_id == expected
        for _ in extension.nodes:
            extension._complete_node()
        if expected=='sandbox':
            extension.player.rect.topleft = (extension.tilemap.width-200,274)
            extension.player.pos.update(extension.player.rect.topleft)
            extension.update(DT)
        extension._go(s.NIVELES[expected]['next'])
        if isinstance(game.scenes.top,BackstageCinematicScene) and game.scenes.top.mode=='exit':
            game.scenes.update(game.scenes.top.duration)
        skip_dialogs(game)
    crash = game.scenes.top
    assert isinstance(crash, CrashScene)
    for _ in range(int(s.RUPTURA_CONGELACION_TIEMPO / DT) + 10):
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
        from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
        if key == "notepad":
            assert isinstance(game.scenes.top, NotepadCinematicScene)
            game.input.update([])
            game.scenes.update(NotepadCinematicScene.ENTRY_DURATION)
        if key == "chrome":
            from niveles._07_chrome.cinematicas.offline_entry_scene import OfflineEntryScene
            assert isinstance(game.scenes.top, OfflineEntryScene)
            game.input.update([])
            game.scenes.update(OfflineEntryScene.ENTRY_DURATION)
        level = game.scenes.top
        assert isinstance(level, LevelScene), key
        if key == "notepad":
            for boss in list(level.bosses):
                boss.alive=False;level._on_enemy_killed(boss);level.enemies.remove(boss)
            for letter in level.letter_keys:
                hit(level, letter)
            teleport(level, level.exits[0].rect)
            game.tick()
            assert isinstance(game.scenes.top, NotepadCinematicScene)
            game.input.update([])
            game.scenes.update(NotepadCinematicScene.SAVE_DURATION)
            game.tick()
            assert isinstance(game.scenes.top, NotepadCinematicScene) and game.scenes.top.exiting
            game.scenes.update(NotepadCinematicScene.EXIT_DURATION)
            skip_dialogs(game)
            desktop = game.scenes.top
            assert isinstance(desktop, DesktopScene)
    assert isinstance(level, OfflineScene)
    teleport(level, pygame.Rect(level.camera_locks[0].x + 2 * T, 0, 10, 14 * T))
    game.tick()
    skip_dialogs(game)
    for antenna in level.antennas:
        for _ in range(s.ANTENA_GOLPES):
            hit(level, antenna)
    for _ in range(int((OfflineEndingScene.EXIT_DURATION + 1) / DT)):
        if any(isinstance(scene, DesktopScene) for scene in game.scenes._stack):
            break
        game.tick()
    skip_dialogs(game)
    desktop = game.scenes.top
    assert isinstance(desktop, DesktopScene)
    word = next(icon for icon in desktop.icons if icon.key == 'word')
    assert not desktop._locked(word)
    teleport(desktop, pygame.Rect(word.rect.x, 0, T, word.rect.top))
    press(game, pygame.K_UP)
    from niveles._08_word.escena import WordScene
    from niveles._08_word.cinematicas.word_entry_scene import WordEntryScene
    assert isinstance(game.scenes.top, WordEntryScene)
    game.scenes.top._finish()
    level = game.scenes.top
    assert isinstance(level, WordScene)
    teleport(level, pygame.Rect(level.camera_locks[0].x+2*T,0,10,14*T))
    game.tick()
    skip_dialogs(game)
    boss = level.bosses[0]
    for _ in range(boss.max_hp):
        boss.state = 'review'
        level.choice_timer.stop()
        hit(level, level.choices[boss.typo_index])
    game.tick()
    from niveles._08_word.cinematicas.word_ending_scene import WordEndingScene
    assert isinstance(game.scenes.top, WordEndingScene) and not game.scenes.top.exiting
    game.scenes.top._finish()
    teleport(level, level.exits[0].rect)
    game.tick()
    assert isinstance(game.scenes.top, WordEndingScene) and game.scenes.top.exiting
    game.scenes.top._finish()
    assert isinstance(game.scenes.top, DesktopScene)
    assert game.save['level'] == 'desktop'
    assert 'word_done' in game.save['flags']
    assert game.save["character"] == character and not any(game.debug.values())
    press(game, pygame.K_ESCAPE)
    assert isinstance(game.scenes.top, PauseScene)
    pygame.quit()


def test_full_demo_path_twice() -> None:
    run_demo_once("hombre")
    run_demo_once("mujer")
