"""Guardián de Prueba (mini-jefe del nivel 2).

Fase 1: camina hacia Pix y lanza un tajo cada 2 s; se esconde tras un pilar `glitch_walls`.
Fase 2 (≤ 4 de vida): salta a su sitio de inicio (el centro de la arena) y alterna 2 s con
escudo (sólido salvo con Clip; solo se le pega desde dentro) y 2 s sin él, con tajos más seguidos.
"""
from niveles._02_castillo import config as cfg

import pygame

import settings as s
from general.core.timer import Timer
from general.entities.bosses.boss_base import BossBase

WINDUP_BLINK = cfg.PRUEBA_GUARDIAN_PREPARACION_PARPADEO
CLOSE_ENOUGH = cfg.PRUEBA_GUARDIAN_CERCANIA_SUFICIENTE


class TestGuardian(BossBase):
    DAMAGE = cfg.PRUEBA_GUARDIAN_DANO
    __test__ = False  # pytest: no es una clase de pruebas
    NAME = cfg.PRUEBA_GUARDIAN_NOMBRE
    SPRITE = "test_guardian"
    HP = cfg.GUARDIAN_VIDA
    SIZE = cfg.PRUEBA_GUARDIAN_TAMANO

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.home_x = float(x)
        self.slash_clock = Timer(cfg.GUARDIAN_TAJO_INTERVALO)
        self.windup = Timer(cfg.GUARDIAN_PREPARACION)
        self.slash = Timer(cfg.GUARDIAN_TAJO_TIEMPO)
        self.shield_clock = Timer(cfg.GUARDIAN_ESCUDO_TIEMPO)
        self.shield_up = False
        self.jumped = False

    @property
    def phase(self) -> int:
        return 2 if self.hp <= cfg.GUARDIAN_FASE2_VIDA else 1

    def can_be_hit(self, player) -> bool:
        shield = self.blocker()
        return shield is None or player.rect.colliderect(shield)

    def blocker(self) -> pygame.Rect | None:
        if not self.shield_up:
            return None
        shield = pygame.Rect((0, 0), cfg.GUARDIAN_ESCUDO_TAMANO)
        shield.center = self.rect.center
        return shield

    def attack_rect(self) -> pygame.Rect | None:
        if not self.slash.active:
            return None
        w, h = cfg.GUARDIAN_TAJO_CAJA_COLISION
        x = self.rect.right if self.facing > 0 else self.rect.left - w
        return pygame.Rect(x, self.rect.bottom - h, w, h)

    def update(self, dt, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        was_winding_up = self.windup.active
        for timer in (self.slash_clock, self.windup, self.slash, self.shield_clock):
            timer.update(dt)
        if not self.active:
            self.fall(dt, tilemap)
            return
        if self.phase == 2 and not self.jumped:
            self._jump_home()
        if self.phase == 2 and not self.shield_clock.active:
            self.shield_up = not self.shield_up
            self.shield_clock.start()

        attacking = self.windup.active or self.slash.active
        if self.vel.y == 0 and not attacking:
            self._chase(dt, player, tilemap)
        if not attacking and not self.slash_clock.active:
            if abs(player.rect.centerx - self.rect.centerx) <= cfg.GUARDIAN_TAJO_RANGO:
                self.windup.start()
                interval = cfg.GUARDIAN_TAJO_INTERVALO / self.phase
                self.slash_clock.start(interval + cfg.GUARDIAN_PREPARACION)
        if was_winding_up and not self.windup.active:
            self.slash.start()
        if self.vel.x and self.vel.y:
            self.move_x(self.vel.x * dt, tilemap)  # en el aire durante el salto
        self.fall(dt, tilemap)
        if self.vel.y == 0:
            self.vel.x = 0

    def _jump_home(self) -> None:
        self.jumped = True
        airtime = 2 * -cfg.GUARDIAN_SALTO_VELOCIDAD / s.GRAVEDAD
        self.vel.update((self.home_x - self.pos.x) / airtime, cfg.GUARDIAN_SALTO_VELOCIDAD)

    def _chase(self, dt, player, tilemap) -> None:
        dx = player.rect.centerx - self.rect.centerx
        if dx:
            self.facing = 1 if dx > 0 else -1
        if abs(dx) > CLOSE_ENOUGH:
            self.move_x(self.facing * cfg.GUARDIAN_VELOCIDAD * dt, tilemap)

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        blink = self.windup.active and int(self.windup.remaining / WINDUP_BLINK) % 2
        if not blink:
            super().draw(surface, offset)
        if shield := self.blocker():
            pygame.draw.rect(surface, s.COLOR_FALLO_CIAN, shield.move(-offset[0], -offset[1]), 1)
        if slash := self.attack_rect():
            pygame.draw.rect(surface, (255, 255, 255), slash.move(-offset[0], -offset[1]))
