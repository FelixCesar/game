"""Física de Pix: altura de salto, coyote time, buffer, paredes y plataformas de un sentido."""
from general.core.resources import map_path

import pygame

import settings as s
from general.entities.player import Player
from general.world.level_loader import find_spawn
from general.world.tilemap import Tilemap

DT = 1 / 60
T = s.TAMANO_BALDOSA
LEGEND = {"#": "solid", "-": "platforms", "^": "hazards", "G": "glitch_walls"}


def make_map(rows: list[str]) -> Tilemap:
    layers = {
        layer: [[c == ch for c in row] for row in rows] for ch, layer in LEGEND.items()
    }
    return Tilemap(len(rows[0]), len(rows), layers)


class FakeInput:
    def __init__(self) -> None:
        self.down: set[str] = set()
        self._pressed: set[str] = set()
        self._released: set[str] = set()

    def press(self, action: str) -> None:
        self.down.add(action)
        self._pressed.add(action)

    def release(self, action: str) -> None:
        self.down.discard(action)
        self._released.add(action)

    def held(self, action: str) -> bool:
        return action in self.down

    def pressed(self, action: str) -> bool:
        return action in self._pressed

    def released(self, action: str) -> bool:
        return action in self._released

    def axis_x(self) -> int:
        return int("right" in self.down) - int("left" in self.down)


def step(player: Player, inp: FakeInput, tilemap: Tilemap, frames: int = 1) -> None:
    for _ in range(frames):
        player.update(DT, inp, tilemap)
        inp._pressed.clear()
        inp._released.clear()


FLAT = ["." * 20] * 9 + ["#" * 20]
FLOOR_TOP = 9 * T


def standing_player(tilemap: Tilemap, x: float = 3 * T) -> tuple[Player, FakeInput]:
    player = Player((x, FLOOR_TOP - s.CAJA_COLISION_JUGADOR[1]))
    inp = FakeInput()
    step(player, inp, tilemap, 5)
    assert player.on_ground
    return player, inp


def jump_height(release_after: int | None) -> int:
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    start, highest = player.rect.bottom, player.rect.bottom
    inp.press("jump")
    for frame in range(60):
        if frame == release_after:
            inp.release("jump")
        step(player, inp, tilemap)
        highest = min(highest, player.rect.bottom)
    return start - highest


def test_full_jump_reaches_about_three_tiles() -> None:
    assert 2.8 * T <= jump_height(None) <= 3.3 * T


def test_releasing_jump_early_cuts_height() -> None:
    assert jump_height(release_after=3) < jump_height(None) / 2


LEDGE = ["." * 20] * 9 + ["######" + "." * 14]


def walk_off_ledge() -> tuple[Player, FakeInput, Tilemap]:
    tilemap = make_map(LEDGE)
    player, inp = standing_player(tilemap, x=T)
    inp.press("right")
    for _ in range(120):
        step(player, inp, tilemap)
        if not player.on_ground:
            return player, inp, tilemap
    raise AssertionError("Pix nunca salió del borde")


def test_coyote_time_allows_late_jump() -> None:
    player, inp, tilemap = walk_off_ledge()
    step(player, inp, tilemap, 3)  # 0.05 s < 0.08 s
    inp.press("jump")
    step(player, inp, tilemap)
    assert player.vel.y < 0


def test_no_jump_after_coyote_time() -> None:
    player, inp, tilemap = walk_off_ledge()
    step(player, inp, tilemap, 8)  # 0.13 s > 0.08 s
    inp.press("jump")
    step(player, inp, tilemap)
    assert player.vel.y > 0


def falling_player(height_px: int) -> tuple[Player, FakeInput, Tilemap]:
    tilemap = make_map(FLAT)
    player = Player((3 * T, FLOOR_TOP - s.CAJA_COLISION_JUGADOR[1] - height_px))
    return player, FakeInput(), tilemap


def test_jump_buffer_jumps_on_landing() -> None:
    player, inp, tilemap = falling_player(2)  # aterriza en ≈ 4 frames
    inp.press("jump")
    jumped = False
    for _ in range(10):
        step(player, inp, tilemap)
        jumped = jumped or player.vel.y < 0
    assert jumped


def test_jump_pressed_too_early_is_ignored() -> None:
    player, inp, tilemap = falling_player(40)  # aterriza en ≈ 18 frames
    inp.press("jump")
    step(player, inp, tilemap, 30)
    assert player.on_ground and player.vel.y == 0


def test_dash_never_goes_through_walls() -> None:
    rows = ["." * 20] * 7 + ["..........#........."] * 2 + ["#" * 20]
    tilemap = make_map(rows)
    player, inp = standing_player(tilemap)
    inp.press("right")
    for _ in range(60):
        inp.press("dash")
        step(player, inp, tilemap)
        assert player.rect.right <= 10 * T


def test_one_way_platform_from_below_and_drop_through() -> None:
    rows = ["." * 20] * 7 + ["..-----............."] + ["." * 20] + ["#" * 20]
    tilemap = make_map(rows)
    platform_top = 7 * T
    player, inp = standing_player(tilemap)
    inp.press("jump")
    step(player, inp, tilemap, 60)
    assert player.on_ground and player.rect.bottom == platform_top

    inp.release("jump")
    inp.press("down")
    step(player, inp, tilemap)
    inp.press("jump")
    step(player, inp, tilemap, 30)
    assert player.on_ground and player.rect.bottom == FLOOR_TOP


def test_test_map_loads_with_spawn() -> None:
    pygame.display.set_mode((1, 1))
    tilemap = Tilemap.from_tmx(map_path('test.tmx'))
    assert find_spawn(tilemap) == (48.0, 200.0)
    assert tilemap.solids_in(pygame.Rect(0, 0, tilemap.width, tilemap.height))
    assert tilemap.tiles_in("hazards", pygame.Rect(0, 0, tilemap.width, tilemap.height))
