"""Partículas cuadradas de 1-2 px con gravedad (muertes de enemigos, glitches)."""

import math
import random
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame

import settings as s
from general.core.timer import Timer

if TYPE_CHECKING:
    from general.entities.player import Player

DUST_INTERVAL = .14
DUST_COLORS = ((188, 159, 111), (221, 199, 151))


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
        self.dust_timer = Timer(DUST_INTERVAL)

    def emit(
        self, pos, count: int, colors, speed: float = 80, life: float = 0.5,
        *, upward: bool = False,
    ) -> None:
        for _ in range(count):
            angle = self.rng.uniform(0, math.tau)
            direction = pygame.Vector2(math.cos(angle), math.sin(angle))
            vel = direction * self.rng.uniform(0.3, 1) * speed
            if upward:
                vel.y = -max(abs(vel.y), speed * .6)
            self.items.append(
                Particle(
                    pygame.Vector2(pos),
                    vel,
                    self.rng.uniform(0.5, 1) * life,
                    self.rng.choice(colors),
                    self.rng.randint(1, 2),
                )
            )

    def movement_feedback(
        self, player: "Player", was_grounded: bool, fall_speed: float, dt: float, reduced: bool
    ) -> None:
        self.dust_timer.update(dt)
        if player.dead or not player.on_ground:
            return
        if not was_grounded and fall_speed > 40:
            feet = (player.rect.centerx, player.rect.bottom - 1)
            count = 1 if reduced else 5
            self.emit(feet, count, DUST_COLORS,
                      speed=48, life=.22, upward=True)
            for index, particle in enumerate(self.items[-count:]):
                particle.pos.x += (1 if index % 2 else -1) * (player.rect.w / 2 + 1)
            self.dust_timer.start()
        elif player.state.value == "run" and not reduced and not self.dust_timer.active:
            feet = (player.rect.centerx - player.facing * (player.rect.w / 2 + 2),
                    player.rect.bottom - 1)
            self.emit(feet, 2, DUST_COLORS, speed=32, life=.16, upward=True)
            self.dust_timer.start()

    def update(self, dt: float) -> None:
        for p in self.items:
            p.vel.y += s.PARTICULA_GRAVEDAD * dt
            p.pos += p.vel * dt
            p.life -= dt
        self.items = [p for p in self.items if p.life > 0]

    def draw(
        self, surface: pygame.Surface, offset: tuple[int, int], blocked: tuple | list = ()
    ) -> None:
        for p in self.items:
            world = pygame.Rect(round(p.pos.x), round(p.pos.y), p.size, p.size)
            if any(world.colliderect(rect) for rect in blocked):
                continue
            x, y = round(p.pos.x) - offset[0], round(p.pos.y) - offset[1]
            surface.fill(p.color, (x, y, p.size, p.size))
