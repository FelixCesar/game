"""Efectos de error sobre una Surface: separación RGB, desplazamiento de líneas y ruido.

Todas las funciones modifican la superficie en el sitio. Con intensidad 0 no hacen nada.
"""

import random

import numpy as np
import pygame


def rgb_split(surface: pygame.Surface, offset: int) -> None:
    """Desplaza el canal rojo `offset` px a la izquierda y el azul a la derecha."""
    if offset <= 0:
        return
    pixels = pygame.surfarray.pixels3d(surface)  # [x, y, canal]
    pixels[:, :, 0] = np.roll(pixels[:, :, 0], -offset, axis=0)
    pixels[:, :, 2] = np.roll(pixels[:, :, 2], offset, axis=0)
    del pixels


def line_shift(surface: pygame.Surface, max_shift: int, rng: random.Random, bands: int = 4) -> None:
    """Mueve en X algunas bandas horizontales al azar."""
    if max_shift <= 0:
        return
    pixels = pygame.surfarray.pixels3d(surface)
    height = pixels.shape[1]
    for _ in range(bands):
        top = rng.randrange(height)
        band_h = rng.randint(1, 6)
        shift = rng.randint(-max_shift, max_shift)
        pixels[:, top : top + band_h] = np.roll(pixels[:, top : top + band_h], shift, axis=0)
    del pixels


def noise(surface: pygame.Surface, amount: float, rng: random.Random) -> None:
    """Ruido de señal RGB, blanco y negro en una fracción de los píxeles."""
    if amount <= 0:
        return
    pixels = pygame.surfarray.pixels3d(surface)
    w, h = pixels.shape[:2]
    count = int(w * h * amount)
    gen = np.random.default_rng(rng.randrange(2**32))
    xs, ys = gen.integers(0, w, count), gen.integers(0, h, count)
    palette = np.array([(0, 0, 0), (255, 255, 255), (255, 24, 78),
                        (57, 255, 20), (24, 85, 255), (245, 33, 238), (34, 237, 255)],
                       dtype=np.uint8)
    pixels[xs, ys] = palette[gen.integers(0, len(palette), count)]
    del pixels
