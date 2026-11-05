"""Dinosaurio de Chrome (jefe de Sin Conexión).

No se le pega: se le vence activando 3 antenas wifi (la escena le quita una "vida" por antena).
Ataques: embestida con aviso, salto que deja caer cactus y rugido que llama 2 pterodáctilos.
Fase 2 (tras 2 antenas): pausas más cortas y embestidas dobles.
"""

import random

import pygame

import settings as s
from src.core.timer import Timer
from src.entities.bosses.boss_base import BossBase
from src.entities.enemies.cactus import falling_cactus
from src.entities.enemies.pterodactyl import Pterodactyl

ATTACKS = ("charge", "jump", "roar")
WARN_BLINK = 0.08
CACTUS_DROP_HEIGHT = 120  # px por encima de Pix
PTERO_SPAWN_DX = 240  # px a la derecha de Pix
PTERO_ROWS = (-40, -8)  # alto y bajo respecto a los pies de Pix
SIGNAL_BAR = (6, 4)  # ancho, paso de altura de cada barra de señal


class ChromeDino(BossBase):
    NAME = "Dinosaurio de Chrome"
    SPRITE = "dino"
    HP = s.DINO_HP
    SIZE = (40, 48)
    INVULNERABLE = True

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.assets = assets
        self.rng = random.Random()
        self.state = "idle"
        self.timer = Timer(s.DINO_IDLE[0])
        self.charges_left = 0
        self.dropped = False

    @property
    def phase(self) -> int:
        return 2 if self.hp <= 1 else 1

    def lose_signal(self) -> None:
        """Una antena más conectada."""
        self.hp -= 1
        self.flash.start()
        if self.hp <= 0:
            self.alive = False

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.timer.update(dt)
        if self.active:
            getattr(self, f"_{self.state}")(dt, player, tilemap)
        self.fall(dt, tilemap)

    def _set(self, state: str, duration: float = 0.0) -> None:
        self.state = state
        self.timer.start(duration)

    def _idle(self, dt, player, tilemap) -> None:
        self.facing = 1 if player.rect.centerx > self.rect.centerx else -1
        if self.timer.active:
            return
        attack = self.rng.choice(ATTACKS)
        if attack == "charge":
            self.charges_left = self.phase  # 1 embestida, o 2 seguidas en fase 2
            self._set("warn", s.DINO_WARN)
        elif attack == "jump":
            self.vel.y = s.DINO_JUMP_VELOCITY
            self.dropped = False
            self._set("jump")
        else:
            for dy in PTERO_ROWS:
                x = player.rect.centerx + PTERO_SPAWN_DX
                ptero = Pterodactyl(x, player.rect.bottom + dy, {}, self.assets)
                ptero.awake = True
                self.spawned.append(ptero)
            self._set("roar", s.DINO_ROAR_TIME)

    def _warn(self, dt, player, tilemap) -> None:
        if not self.timer.active:
            self._set("charge", s.DINO_CHARGE_TIME)

    def _charge(self, dt, player, tilemap) -> None:
        hit_wall = self.move_x(self.facing * s.DINO_CHARGE_SPEED * dt, tilemap)
        if hit_wall or not self.timer.active:
            self.charges_left -= 1
            if self.charges_left > 0:
                self.facing = -self.facing
                self._set("warn", s.DINO_WARN / 2)
            else:
                self._set("idle", s.DINO_IDLE[self.phase - 1])

    def _jump(self, dt, player, tilemap) -> None:
        if not self.dropped and self.vel.y >= 0:  # en lo más alto: suelta los cactus
            self.dropped = True
            top = player.rect.bottom - CACTUS_DROP_HEIGHT
            for dx in (-s.DINO_CACTUS_SPREAD, 0, s.DINO_CACTUS_SPREAD):
                self.spawned.append(falling_cactus(player.rect.centerx + dx, top, self.assets))
        elif self.dropped and self.vel.y == 0:
            self._set("idle", s.DINO_IDLE[self.phase - 1])

    def _roar(self, dt, player, tilemap) -> None:
        if not self.timer.active:
            self._set("idle", s.DINO_IDLE[self.phase - 1])

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        if self.state == "warn" and int(self.timer.remaining / WARN_BLINK) % 2:
            return
        super().draw(surface, offset)

    def draw_bar(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        """Barras de señal wifi: una se enciende por antena activada."""
        label = font.render("Señal", False, s.COLOR_TEXT)
        x, bottom = surface.get_width() // 2 - 20, 30
        surface.blit(label, label.get_rect(bottomright=(x - 4, bottom)))
        w, step = SIGNAL_BAR
        for i in range(self.max_hp):
            bar = pygame.Rect(x + i * (w + 2), bottom - step * (i + 1), w, step * (i + 1))
            on = i < self.max_hp - self.hp
            surface.fill(s.COLOR_GLITCH_GREEN if on else s.COLOR_WINDOW_BORDER, bar)
