"""Barra de estabilidad: coste, retardo de regeneración, tope, micro-errores y aturdimiento."""

import random

import pygame

import settings as s
from general.fx import glitch_fx
from general.glitches.stability import Stability
from test_player_physics import FLAT, make_map, standing_player, step


def test_spend_waits_then_regenerates_to_max() -> None:
    bar = Stability()
    assert not bar.spend(30)
    assert bar.value == 70
    bar.update(s.ESTABILIDAD_REGENERACION_ESPERA - 0.01)
    assert bar.value == 70  # aún no empieza a regenerar
    for _ in range(600):
        bar.update(1 / 60)
    assert bar.value == s.ESTABILIDAD_MAXIMO


def test_reaching_zero_reports_stun() -> None:
    bar = Stability()
    bar.spend(60)
    assert bar.spend(60) and bar.value == 0 and bar.unstable


def test_micro_errors_only_when_unstable() -> None:
    bar = Stability(random.Random(1))
    for _ in range(60 * 20):
        bar.update(1 / 60)
        bar.regen_delay.start()  # mantener la barra donde está
        assert bar.micro_error is None
    bar.value = 10
    seen = set()
    for _ in range(60 * 60):
        bar.update(1 / 60)
        bar.regen_delay.start()
        seen.add(bar.micro_error)
    assert {"invert", "skip"} <= seen


def test_player_stunned_and_loses_heart_at_zero() -> None:
    tilemap = make_map(FLAT)
    player, inp = standing_player(tilemap)
    player.unlock("clip")
    hp = player.hp
    for _ in range(4):  # 4 × 30 > 100
        inp.press("glitch")
        step(player, inp, tilemap, int(s.CLIP_RECARGA * 60) + 1)
        if player.stun.active or player.hp < hp:
            break
    assert player.hp == hp - s.ESTABILIDAD_ATURDIMIENTO_DANO


def test_fx_keep_size_and_change_pixels() -> None:
    surface = pygame.Surface((32, 16))
    surface.fill((10, 20, 30), (0, 0, 16, 16))
    before = pygame.image.tobytes(surface, "RGB")
    rng = random.Random(0)
    glitch_fx.rgb_split(surface, 2)
    glitch_fx.line_shift(surface, 3, rng)
    glitch_fx.noise(surface, 0.1, rng)
    assert surface.get_size() == (32, 16)
    assert pygame.image.tobytes(surface, "RGB") != before
    untouched = surface.copy()
    glitch_fx.rgb_split(surface, 0)
    glitch_fx.noise(surface, 0, rng)
    assert pygame.image.tobytes(surface, "RGB") == pygame.image.tobytes(untouched, "RGB")
