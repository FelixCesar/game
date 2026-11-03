"""Partículas cuadradas de 1-2 px con gravedad (muertes de enemigos, glitches)."""

import math
import random
from dataclasses import dataclass

import pygame

import settings as s


@dataclass
class Particle:
    pos: pygame.Vector2
    vel: pygame.Vector2
    life: float
    color: tuple[int, int, int]
    size: int


class Particles:
    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.items: list[Particle] = []

    def emit(self, pos, count: int, colors, speed: float = 80, life: float = 0.5) -> None:
        for _ in range(count):
            angle = self.rng.uniform(0, math.tau)
            direction = pygame.Vector2(math.cos(angle), math.sin(angle))
            vel = direction * self.rng.uniform(0.3, 1) * speed
            self.items.append(
                Particle(
                    pygame.Vector2(pos),
                    vel,
                    self.rng.uniform(0.5, 1) * life,
                    self.rng.choice(colors),
                    self.rng.randint(1, 2),
                )
            )

    def update(self, dt: float) -> None:
        for p in self.items:
            p.vel.y += s.PARTICLE_GRAVITY * dt
            p.pos += p.vel * dt
            p.life -= dt
        self.items = [p for p in self.items if p.life > 0]

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        for p in self.items:
            x, y = round(p.pos.x) - offset[0], round(p.pos.y) - offset[1]
            surface.fill(p.color, (x, y, p.size, p.size))
