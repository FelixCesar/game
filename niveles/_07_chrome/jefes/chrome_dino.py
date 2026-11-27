"""Dinosaurio de Chrome (jefe de Sin Conexión).

No se le pega: se le vence activando 3 antenas wifi (la escena le quita una "vida" por antena).
Ataques: embestida con aviso, salto que deja caer cactus y rugido que llama 2 pterodáctilos.
Fase 2 (tras 2 antenas): pausas más cortas y embestidas dobles.
"""
from niveles._07_chrome import config as cfg

import random

import pygame

import settings as s
from general.core.timer import Timer
from general.entities.bosses.boss_base import BossBase
from niveles._07_chrome.enemigos.cactus import falling_cactus
from niveles._07_chrome.enemigos.pterodactyl import Pterodactyl

ATTACKS = ("charge", "jump", "roar")
WARN_BLINK = cfg.CHROME_DINOSAURIO_AVISO_PARPADEO
CACTUS_DROP_HEIGHT = cfg.CHROME_DINOSAURIO_CACTUS_DESCENSO_ALTO
PTERO_SPAWN_DX = cfg.CHROME_DINOSAURIO_PTERODACTILO_APARICION_DISTANCIA_X
PTERO_ROWS = cfg.CHROME_DINOSAURIO_PTERODACTILO_FILAS
SIGNAL_BAR = cfg.CHROME_DINOSAURIO_SENAL_BARRA


class ChromeDino(BossBase):
    DAMAGE = cfg.CHROME_DINOSAURIO_DANO
    NAME = cfg.CHROME_DINOSAURIO_NOMBRE
    SPRITE = "dino"
    HP = cfg.DINOSAURIO_VIDA
    SIZE = cfg.CHROME_DINOSAURIO_TAMANO
    INVULNERABLE = cfg.CHROME_DINOSAURIO_INVULNERABLE

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.assets = assets
        self.rng = random.Random()
        self.state = "idle"
        self.timer = Timer(cfg.DINOSAURIO_REPOSO[0])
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
            self._set("warn", cfg.DINOSAURIO_AVISO)
        elif attack == "jump":
            self.vel.y = cfg.DINOSAURIO_SALTO_VELOCIDAD
            self.dropped = False
            self._set("jump")
        else:
            for dy in PTERO_ROWS:
                x = player.rect.centerx + PTERO_SPAWN_DX
                ptero = Pterodactyl(x, player.rect.bottom + dy, {}, self.assets)
                ptero.awake = True
                self.spawned.append(ptero)
            self._set("roar", cfg.DINOSAURIO_RUGIDO_TIEMPO)

    def _warn(self, dt, player, tilemap) -> None:
        if not self.timer.active:
            self._set("charge", cfg.DINOSAURIO_EMBESTIDA_TIEMPO)

    def _charge(self, dt, player, tilemap) -> None:
        hit_wall = self.move_x(self.facing * cfg.DINOSAURIO_EMBESTIDA_VELOCIDAD * dt, tilemap)
        if hit_wall or not self.timer.active:
            self.charges_left -= 1
            if self.charges_left > 0:
                self.facing = -self.facing
                self._set("warn", cfg.DINOSAURIO_AVISO / 2)
            else:
                self._set("idle", cfg.DINOSAURIO_REPOSO[self.phase - 1])

    def _jump(self, dt, player, tilemap) -> None:
        if not self.dropped and self.vel.y >= 0:  # en lo más alto: suelta los cactus
            self.dropped = True
            top = player.rect.bottom - CACTUS_DROP_HEIGHT
            for dx in (-cfg.DINOSAURIO_CACTUS_DISPERSION, 0, cfg.DINOSAURIO_CACTUS_DISPERSION):
                self.spawned.append(falling_cactus(player.rect.centerx + dx, top, self.assets))
        elif self.dropped and self.vel.y == 0:
            self._set("idle", cfg.DINOSAURIO_REPOSO[self.phase - 1])

    def _roar(self, dt, player, tilemap) -> None:
        if not self.timer.active:
            self._set("idle", cfg.DINOSAURIO_REPOSO[self.phase - 1])

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        if self.state == "warn" and int(self.timer.remaining / WARN_BLINK) % 2:
            return
        super().draw(surface, offset)

    def draw_bar(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        """Barras de señal wifi: una se enciende por antena activada."""
        label = font.render("Señal", False, s.COLOR_TEXTO)
        x, bottom = surface.get_width() // 2 - 20, 30
        surface.blit(label, label.get_rect(bottomright=(x - 4, bottom)))
        w, step = SIGNAL_BAR
        for i in range(self.max_hp):
            bar = pygame.Rect(x + i * (w + 2), bottom - step * (i + 1), w, step * (i + 1))
            on = i < self.max_hp - self.hp
            surface.fill(s.COLOR_FALLO_VERDE if on else s.COLOR_VENTANA_BORDE, bar)
