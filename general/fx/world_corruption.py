"""Deterioro espacial del Acto 1; solo modifica fondos y decoración sin colisión."""

import pygame

from general.fx.digital_corruption import draw_signal_patch

CORRUPTION_RANGES = {"level1": (0.0, 0.0), "level2": (0.0, 1.0)}
GRID = 32


def corruption_at(level_id: str, world_x: float, width: int) -> float:
    if level_id not in CORRUPTION_RANGES:
        return 0.0
    start, end = CORRUPTION_RANGES[level_id]
    progress = max(0.0, min(1.0, world_x / max(1, width)))
    return start + (end - start) * progress


def draw_background_corruption(
    surface: pygame.Surface, level_id: str, width: int, view: pygame.Rect,
    time: float, reduce_effects: bool,
) -> None:
    """Señal RGB rota anclada al mundo, siempre detrás de lo jugable."""
    if level_id not in CORRUPTION_RANGES:
        return
    sx, sy = surface.get_width() / view.w, surface.get_height() / view.h
    phase = 0 if reduce_effects else int(time * 4) % 3
    for wx in range((view.left // GRID) * GRID, view.right + GRID, GRID):
        amount = corruption_at(level_id, wx, width)
        for wy in range((view.top // GRID) * GRID, view.bottom + GRID, GRID):
            seed = (wx // GRID * 73 + wy // GRID * 37) % 101
            if seed >= amount * 26:
                continue
            rect = pygame.Rect(round((wx + 5 - view.x) * sx),
                               round((wy + 6 - view.y) * sy),
                               round((8 + seed % 13) * sx), round((4 + seed % 9) * sy))
            rect.w = round((18 + amount * 18 + seed % 11) * sx)
            draw_signal_patch(surface, rect, seed, phase, 150 if reduce_effects else 200)
        if level_id == "level2" and amount > .65 and (wx // GRID) % 5 == 0:
            for index in range(4):
                band = pygame.Rect(round((wx - view.x) * sx),
                                   round((index * 37 + 13 - view.y) * sy),
                                   round(46 * sx), max(2, round(3 * sy)))
                draw_signal_patch(surface, band, index + wx // GRID, phase,
                                  120 if reduce_effects else 190)


def draw_broken_decoration(
    surface: pygame.Surface, image: pygame.Surface, dest: pygame.Rect, amount: float,
    seed: int, time: float, reduce_effects: bool,
) -> None:
    """Recupera el fondo bajo huecos de la decoración, sin tocar la fuente ni el suelo."""
    visible = dest.clip(surface.get_rect())
    if not visible:
        return
    behind = surface.subsurface(visible).copy()
    surface.blit(image, dest)
    if amount < .1:
        return
    phase = 0 if reduce_effects else int(time * 4) % 3
    for index in range(max(1, int(amount * 16))):
        x = round(dest.w * (.15 + ((seed + index * 23) % 65) / 100))
        y = round(dest.h * (.14 + ((seed + index * 31) % 58) / 100))
        if image.get_at((min(image.get_width() - 1, x), min(image.get_height() - 1, y))).a < 100:
            continue
        hole = pygame.Rect(dest.x + x, dest.y + y, max(4, round(dest.w * .14)),
                           max(3, round(dest.h * .065))).clip(visible)
        if not hole:
            continue
        surface.blit(behind, hole, hole.move(-visible.x, -visible.y))
        draw_signal_patch(surface, hole, seed + index, phase, 180 if reduce_effects else 230)
        if phase:
            strip = pygame.Rect(hole.x, hole.y, hole.w, max(1, hole.h // 3))
            local = strip.move(-dest.x, -dest.y)
            surface.blit(image, strip.move(phase * 2, 0), local)
