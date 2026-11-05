"""Guardián de Prueba (mini-jefe del nivel 2).

Fase 1: camina hacia Pix y lanza un tajo cada 2 s; se esconde tras un pilar `glitch_walls`.
Fase 2 (≤ 4 de vida): salta a su sitio de inicio (el centro de la arena) y alterna 2 s con
escudo (sólido salvo con Clip; solo se le pega desde dentro) y 2 s sin él, con tajos más seguidos.
"""

import pygame

import settings as s
from src.core.timer import Timer
from src.entities.bosses.boss_base import BossBase

WINDUP_BLINK = 0.05
CLOSE_ENOUGH = 8  # px: deja de acercarse para no temblar encima de Pix


class TestGuardian(BossBase):
    __test__ = False  # pytest: no es una clase de pruebas
    NAME = "Guardián de Prueba"
    SPRITE = "test_guardian"
    HP = s.GUARDIAN_HP
    SIZE = (20, 26)

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.home_x = float(x)
        self.slash_clock = Timer(s.GUARDIAN_SLASH_INTERVAL)
        self.windup = Timer(s.GUARDIAN_WINDUP)
        self.slash = Timer(s.GUARDIAN_SLASH_TIME)
        self.shield_clock = Timer(s.GUARDIAN_SHIELD_TIME)
        self.shield_up = False
        self.jumped = False

    @property
    def phase(self) -> int:
        return 2 if self.hp <= s.GUARDIAN_PHASE2_HP else 1

    def can_be_hit(self, player) -> bool:
        shield = self.blocker()
        return shield is None or player.rect.colliderect(shield)

    def blocker(self) -> pygame.Rect | None:
        if not self.shield_up:
            return None
        shield = pygame.Rect((0, 0), s.GUARDIAN_SHIELD_SIZE)
        shield.center = self.rect.center
        return shield

    def attack_rect(self) -> pygame.Rect | None:
        if not self.slash.active:
            return None
        w, h = s.GUARDIAN_SLASH_HITBOX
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
            if abs(player.rect.centerx - self.rect.centerx) <= s.GUARDIAN_SLASH_RANGE:
                self.windup.start()
                interval = s.GUARDIAN_SLASH_INTERVAL / self.phase
                self.slash_clock.start(interval + s.GUARDIAN_WINDUP)
        if was_winding_up and not self.windup.active:
            self.slash.start()
        if self.vel.x and self.vel.y:
            self._move_x(self.vel.x * dt, tilemap)  # en el aire durante el salto
        self.fall(dt, tilemap)
        if self.vel.y == 0:
            self.vel.x = 0

    def _jump_home(self) -> None:
        self.jumped = True
        airtime = 2 * -s.GUARDIAN_JUMP_VELOCITY / s.GRAVITY
        self.vel.update((self.home_x - self.pos.x) / airtime, s.GUARDIAN_JUMP_VELOCITY)

    def _chase(self, dt, player, tilemap) -> None:
        dx = player.rect.centerx - self.rect.centerx
        if dx:
            self.facing = 1 if dx > 0 else -1
        if abs(dx) > CLOSE_ENOUGH:
            self._move_x(self.facing * s.GUARDIAN_SPEED * dt, tilemap)

    def _move_x(self, dx: float, tilemap) -> None:
        self.pos.x += dx
        self.rect.x = round(self.pos.x)
        for tile in tilemap.solids_in(self.rect):
            if dx > 0:
                self.rect.right = tile.left
            elif dx < 0:
                self.rect.left = tile.right
            self.pos.x = self.rect.x

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        blink = self.windup.active and int(self.windup.remaining / WINDUP_BLINK) % 2
        if not blink:
            super().draw(surface, offset)
        if shield := self.blocker():
            pygame.draw.rect(surface, s.COLOR_GLITCH_CYAN, shield.move(-offset[0], -offset[1]), 1)
        if slash := self.attack_rect():
            pygame.draw.rect(surface, (255, 255, 255), slash.move(-offset[0], -offset[1]))
