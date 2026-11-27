"""Transiciones: pantalla que se rompe en trozos que caen, y fundidos."""

import random

import pygame

import settings as s

PIECE_SPIN = 180  # grados por segundo como máximo
PIECE_PUSH = 60  # px/s de velocidad horizontal inicial como máximo


class Shatter:
    """Fracturas con bordes compartidos: cubren la fuente sin huecos ni teselas rectangulares."""

    def __init__(self, image: pygame.Surface, rng: random.Random | None = None,
                 grid: tuple[int, int] | None = None) -> None:
        rng = rng or random.Random()
        cols, rows = grid if grid is not None else s.FRAGMENTACION_RUPTURA
        if any(not isinstance(n, int) or isinstance(n, bool) or n <= 0 for n in (cols, rows)):
            raise ValueError('FRAGMENTACION_RUPTURA requiere dos enteros positivos: columnas y filas')
        self.size = image.get_size()
        ratio = image.get_height() / s.ALTO_INTERNO
        xs = [col * image.get_width() // cols for col in range(cols + 1)]
        ys = [row * image.get_height() // rows for row in range(rows + 1)]
        horizontal = [[((xs[col] + xs[col + 1]) // 2,
                        ys[row] + (round(rng.uniform(-.18, .18) * image.get_height() / rows)
                                   if 0 < row < rows else 0)) for col in range(cols)]
                      for row in range(rows + 1)]
        vertical = [[(xs[col] + (round(rng.uniform(-.18, .18) * image.get_width() / cols)
                                if 0 < col < cols else 0),
                      (ys[row] + ys[row + 1]) // 2) for col in range(cols + 1)]
                    for row in range(rows)]
        self.pieces = []
        for row in range(rows):
            for col in range(cols):
                left, right = xs[col], xs[col + 1]
                top, bottom = ys[row], ys[row + 1]
                points = [(left, top), horizontal[row][col], (right, top), vertical[row][col + 1],
                          (right, bottom), horizontal[row + 1][col], (left, bottom), vertical[row][col]]
                x0, y0 = min(x for x, _ in points), min(y for _, y in points)
                rect = pygame.Rect(x0, y0, max(x for x, _ in points) - x0,
                                   max(y for _, y in points) - y0)
                piece = pygame.Surface(rect.size, pygame.SRCALPHA)  # sin esquinas negras al girar
                piece.blit(image, (0, 0), rect)
                mask = pygame.Surface(rect.size, pygame.SRCALPHA)
                pygame.draw.polygon(mask, 'white', [(x - x0, y - y0) for x, y in points])
                piece.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                self.pieces.append(
                    {
                        "image": piece,
                        "pos": pygame.Vector2(rect.center),
                        "vel": pygame.Vector2(rng.uniform(-PIECE_PUSH, PIECE_PUSH) * ratio, 0),
                        "angle": 0.0,
                        "depth": rng.uniform(.75, 1.3),
                        "age": 0.0,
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
            p["age"] += dt
            p["vel"].y += s.GRAVEDAD * self.size[1] / s.ALTO_INTERNO * p['depth'] * dt
            p["pos"] += p["vel"] * dt
            p["angle"] += p["spin"] * dt

    @property
    def done(self) -> bool:
        """Todos los trozos salieron por abajo."""
        bottom = self.size[1] + max(p["image"].get_height() for p in self.pieces)
        return all(p["pos"].y > bottom for p in self.pieces)

    def draw(self, surface: pygame.Surface) -> None:
        ratio = surface.get_width() / self.size[0]
        for p in self.pieces:
            image = p["image"]
            perspective = 1 + max(0, p['depth'] - 1) * min(.4, p['age']) * .5
            draw_scale = ratio * perspective
            center = (round(p["pos"].x * ratio), round(p["pos"].y * ratio))
            radius = (image.get_width() + image.get_height()) * draw_scale / 2
            if (center[0] + radius < 0 or center[0] - radius > surface.get_width()
                    or center[1] - radius > surface.get_height()):
                continue
            if draw_scale != 1:
                image = pygame.transform.scale(image, (max(1, round(image.get_width() * draw_scale)),
                                                       max(1, round(image.get_height() * draw_scale))))
            if p["angle"]:
                image = pygame.transform.rotate(image, p["angle"])
            surface.blit(image, image.get_rect(center=center))


def fade(surface: pygame.Surface, amount: float, color=(0, 0, 0)) -> None:
    """Cubre la pantalla con `color`; `amount` entre 0 (nada) y 1 (opaco)."""
    if amount <= 0:
        return
    veil = pygame.Surface(surface.get_size())
    veil.fill(color)
    veil.set_alpha(round(255 * min(amount, 1.0)))
    surface.blit(veil, (0, 0))
