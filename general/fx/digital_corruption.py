"""Fragmentos de señal rota: RGB, ruido y dameros pequeños, sin imágenes externas."""

from functools import lru_cache
from random import Random

import pygame

COLORS = ("#FF184E", "#39FF14", "#1855FF", "#F521EE", "#22EDFF", "#FFF523", "#FFFFFF")


@lru_cache(maxsize=48)
def signal_patch(seed: int, phase: int) -> pygame.Surface:
    rng = Random(seed * 109 + phase * 47)
    patch = pygame.Surface((128, 48), pygame.SRCALPHA)
    # Franjas discontinuas: el hueco entre errores deja ver el escenario.
    for _ in range(22):
        x, y = rng.randrange(120), rng.randrange(46)
        w, h = rng.randrange(4, 40), rng.randrange(1, 4)
        color = COLORS[rng.randrange(len(COLORS))]
        patch.fill(color, (x, y, w, h))
        if rng.randrange(3) == 0:
            patch.fill("#080A13", (x - 2, y + h, w + 4, 2))
    for _ in range(150):
        patch.set_at((rng.randrange(128), rng.randrange(48)), rng.choice(COLORS))
    for _ in range(3):
        x, y = rng.randrange(100), rng.randrange(36)
        for row in range(4):
            for col in range(10):
                patch.fill("#FFFFFF" if (row + col) % 2 else "#080A13",
                           (x + col * 2, y + row * 2, 2, 2))
    return patch


def draw_signal_patch(surface, rect, seed, phase, alpha=210):
    patch = pygame.transform.scale(signal_patch(seed % 16, phase), rect.size)
    patch.set_alpha(alpha)
    surface.blit(patch, rect)
