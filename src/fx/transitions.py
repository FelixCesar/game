"""Transiciones: pantalla que se rompe en trozos que caen, y fundidos."""

import random

import pygame

import settings as s

PIECE_SPIN = 180  # grados por segundo como máximo
PIECE_PUSH = 60  # px/s de velocidad horizontal inicial como máximo


class Shatter:
    """Parte una imagen en una rejilla de trozos que giran y caen con gravedad."""

    def __init__(self, image: pygame.Surface, rng: random.Random | None = None) -> None:
        rng = rng or random.Random()
        cols, rows = s.CRASH_PIECES
        w, h = image.get_width() // cols, image.get_height() // rows
        self.pieces = []
        for row in range(rows):
            for col in range(cols):
                rect = pygame.Rect(col * w, row * h, w, h)
                piece = pygame.Surface(rect.size, pygame.SRCALPHA)  # sin esquinas negras al girar
                piece.blit(image, (0, 0), rect)
                self.pieces.append(
                    {
                        "image": piece,
                        "pos": pygame.Vector2(rect.center),
                        "vel": pygame.Vector2(rng.uniform(-PIECE_PUSH, PIECE_PUSH), 0),
                        "angle": 0.0,
                        "spin": rng.uniform(-PIECE_SPIN, PIECE_SPIN),
                        # los de abajo caen antes, como si se derrumbara desde el suelo
                        "delay": (rows - 1 - row) * 0.08 + rng.uniform(0, 0.1),
                    }
                )

    def update(self, dt: float) -> None:
        for p in self.pieces:
            if p["delay"] > 0:
                p["delay"] -= dt
                continue
            p["vel"].y += s.GRAVITY * dt
            p["pos"] += p["vel"] * dt
            p["angle"] += p["spin"] * dt

    @property
    def done(self) -> bool:
        """Todos los trozos salieron por abajo."""
        bottom = s.INTERNAL_HEIGHT + max(p["image"].get_height() for p in self.pieces)
        return all(p["pos"].y > bottom for p in self.pieces)

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.pieces:
            image = pygame.transform.rotate(p["image"], p["angle"]) if p["angle"] else p["image"]
            surface.blit(image, image.get_rect(center=p["pos"]))


def fade(surface: pygame.Surface, amount: float, color=(0, 0, 0)) -> None:
    """Cubre la pantalla con `color`; `amount` entre 0 (nada) y 1 (opaco)."""
    if amount <= 0:
        return
    veil = pygame.Surface(surface.get_size())
    veil.fill(color)
    veil.set_alpha(round(255 * min(amount, 1.0)))
    surface.blit(veil, (0, 0))
