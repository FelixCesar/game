"""Acto 1: mapas de los niveles 1 y 2, diálogos, salidas, Guardián de Prueba y tramos jugables."""
from general.core.resources import map_path

import pygame
from pygame.event import Event

import settings as s
from general.core.game import Game
from niveles._02_castillo.jefes.test_guardian import TestGuardian
from general.entities.player import Player
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from general.scenes.dialog_scene import DialogScene
from general.scenes.level_scene import LevelScene
from general.scenes.title_scene import TitleScene
from general.world.level_loader import build_entities
from general.world.tilemap import Tilemap
from test_player_physics import FLAT, FLOOR_TOP, FakeInput, T, make_map, step


def load(level_id: str) -> Tilemap:
    pygame.display.set_mode((1, 1))
    return Tilemap.from_tmx(map_path(f'{level_id}.tmx'))


def test_act1_maps_have_what_the_design_asks() -> None:
    for level_id in s.ORDEN_NIVELES:
        entities = build_entities(load(level_id), level_id, set())
        fragments = [p for p in entities.pickups if p.kind == "fragment"]
        assert len(fragments) == s.FRAGMENTOS_POR_NIVEL, level_id
        assert entities.exits and entities.checkpoints
    level1 = build_entities(load("level1"), "level1", set())
    assert level1.exits[0].target == "level2" and len(level1.talkers) >= 3
    level2 = build_entities(load("level2"), "level2", set())
    assert [t.event for t in level2.triggers] == ["unlock_clip"]
    assert len(level2.bosses) == 1 and level2.camera_locks
    assert level2.exits[0].target == "missing"


# --- Tramos jugables (solo física de Pix sobre el mapa real) ---


def place(tilemap: Tilemap, col: float, ground_row: int, clip: bool = False):
    player = Player((col * T, ground_row * T - s.CAJA_COLISION_JUGADOR[1]))
    if clip:
        player.unlock("clip")
    inp = FakeInput()
    step(player, inp, tilemap, 5)
    assert player.on_ground
    return player, inp


def run_right(player, inp, tilemap, frames: int, jump_every: int = 0, until_x: float = 1e9):
    inp.press("right")
    for f in range(frames):
        if jump_every and f % jump_every == 0 and player.on_ground:
            inp.press("jump")
        elif jump_every and f % jump_every == jump_every // 2:
            inp.release("jump")
        step(player, inp, tilemap)
        if player.rect.left >= until_x:
            break


def test_level1_dash_gap_needs_dash() -> None:
    tilemap = load("level1")
    for use_dash in (False, True):
        player, inp = place(tilemap, 44, 14)
        inp.press("right")
        step(player, inp, tilemap, 30)  # toma carrera hasta el borde (col 47)
        while player.rect.right < 48 * T - 2:
            step(player, inp, tilemap)
        inp.press("jump")
        step(player, inp, tilemap, 15)
        if use_dash:
            inp.press("dash")
        step(player, inp, tilemap, 60)
        crossed = player.on_ground and player.rect.left >= 54 * T
        assert crossed == use_dash


def test_level2_blinking_wall_needs_clip() -> None:
    tilemap = load("level2")
    for clip in (False, True):
        player, inp = place(tilemap, 27, 12, clip=clip)
        inp.press("right")
        step(player, inp, tilemap, 10)
        inp.press("glitch")
        step(player, inp, tilemap, 60)
        assert (player.rect.left > 31 * T) == clip


def test_level2_secret_room_in_and_out() -> None:
    tilemap = load("level2")
    player, inp = place(tilemap, 53, 12, clip=True)
    inp.press("glitch")
    step(player, inp, tilemap, 60)
    assert player.on_ground and player.rect.bottom == 16 * T  # dentro de la sala secreta
    run_right(player, inp, tilemap, 400, jump_every=24, until_x=64 * T)
    inp.release("right")
    step(player, inp, tilemap, 40)  # aterriza
    assert player.rect.left >= 63 * T and player.rect.bottom == 12 * T


def test_level2_sealed_room_only_exits_with_clip() -> None:
    tilemap = load("level2")
    player, inp = place(tilemap, 63, 12, clip=True)
    run_right(player, inp, tilemap, 400, jump_every=24, until_x=74 * T)
    step(player, inp, tilemap, 30)
    assert player.rect.bottom == 12 * T and 72 * T <= player.rect.left < 83 * T
    run_right(player, inp, tilemap, 300, jump_every=24)  # sin Clip no sale
    assert player.rect.right <= 83 * T
    inp.press("glitch")
    step(player, inp, tilemap, 60)
    assert player.rect.left > 84 * T


# --- Guardián de Prueba ---


def guardian_on_flat() -> tuple[TestGuardian, Player, Tilemap]:
    tilemap = make_map(FLAT)
    guardian = TestGuardian(12 * T, FLOOR_TOP - 26, {})
    guardian.activate()
    player = Player((9 * T, FLOOR_TOP - 14))
    return guardian, player, tilemap


def test_guardian_slashes_after_warning() -> None:
    guardian, player, tilemap = guardian_on_flat()
    slashed = False
    for _ in range(int(3 * 60)):
        guardian.update(1 / 60, player, tilemap)
        slashed = slashed or guardian.attack_rect() is not None
    assert slashed


def test_guardian_phase2_shield_blocks_unless_inside() -> None:
    guardian, player, tilemap = guardian_on_flat()
    guardian.hp = s.GUARDIAN_FASE2_VIDA
    assert guardian.phase == 2
    for _ in range(90):
        guardian.update(1 / 60, player, tilemap)
        if guardian.shield_up:
            break
    shield = guardian.blocker()
    assert shield and not guardian.can_be_hit(player)
    player.rect.center = guardian.rect.center  # dentro del escudo (llegó con Clip)
    assert guardian.can_be_hit(player)


# --- Flujo de escenas ---


def start(level_id: str) -> tuple[Game, LevelScene]:
    game = Game()
    game.scenes.push(TitleScene(game))
    level = LevelScene(game, level_id)
    game.scenes.push(level)
    return game, level


def press(game: Game, key: int) -> None:
    pygame.event.post(Event(pygame.KEYDOWN, key=key))
    game.tick()
    pygame.event.post(Event(pygame.KEYUP, key=key))
    game.tick()


def test_sign_opens_dialog_and_closes() -> None:
    game, level = start("level1")
    sign = level.talkers[1]
    level.player.rect.midbottom = sign.rect.midbottom
    level.player.pos.update(level.player.rect.topleft)
    press(game, pygame.K_UP)
    assert isinstance(game.scenes.top, DialogScene)
    for _ in range(10):
        press(game, pygame.K_RETURN)
    assert game.scenes.top is level
    pygame.quit()


def test_level1_exit_goes_to_level2() -> None:
    game, level = start("level1")
    level.player.rect.center = level.exits[0].rect.center
    level.player.pos.update(level.player.rect.topleft)
    game.tick()
    top = game.scenes.top
    from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene
    assert isinstance(top, CastleEntryScene)
    press(game, pygame.K_ESCAPE)
    top = game.scenes.top
    assert isinstance(top, LevelScene) and top.level_id == "level2"
    assert game.save["level"] == "level2"
    pygame.quit()


def test_level2_exit_locked_until_boss_dies() -> None:
    game, level = start("level2")
    exit_ = level.exits[0]
    level.player.rect.center = exit_.rect.center
    level.player.pos.update(level.player.rect.topleft)
    game.tick()
    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene
    if isinstance(game.scenes.top, GuardianIntroScene):
        press(game, pygame.K_ESCAPE)
    while isinstance(game.scenes.top, DialogScene):
        press(game, pygame.K_RETURN)
    assert game.scenes.top is level
    boss = level.bosses[0]
    boss.hp = 1
    boss.take_hit(1)
    level._on_enemy_killed(boss)
    level.enemies.remove(boss)
    from niveles._02_castillo.cinematicas.guardian_defeat_scene import GuardianDefeatScene
    assert isinstance(game.scenes.top, GuardianDefeatScene)
    game.scenes.update(GuardianDefeatScene.DURATION)
    level.player.rect.center = exit_.rect.center
    level.player.pos.update(level.player.rect.topleft)
    game.tick()
    from general.scenes.campaign_scene import CampaignScene
    while isinstance(game.scenes.top, DialogScene):
        game.scenes.pop()
    from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
    if isinstance(game.scenes.top,BackstageCinematicScene):
        game.scenes.update(game.scenes.top.duration)
    assert isinstance(game.scenes.top, CampaignScene) and game.scenes.top.level_id == 'missing'
    pygame.quit()
