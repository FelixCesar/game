"""Cursor final: clic anunciado, arrastre y selección; vulnerable tras atacar."""
from niveles._15_umbral import config as cfg
import pygame

from general.entities.bosses.boss_base import BossBase


class CursorBoss(BossBase):
    DAMAGE = cfg.CURSOR_JEFE_DANO
    NAME = cfg.CURSOR_JEFE_NOMBRE
    SIZE = cfg.CURSOR_JEFE_TAMANO
    HP = cfg.CURSOR_JEFE_VIDA
    WARN_TIME, ATTACK_TIME, RECOVER_TIME = cfg.CURSOR_JEFE_AVISO_TIEMPO, cfg.CURSOR_JEFE_ATAQUE_TIEMPO, cfg.CURSOR_JEFE_RECUPERACION_TIEMPO
    DRAG_SPEED = cfg.CURSOR_JEFE_ARRASTRE_VELOCIDAD

    def __init__(self, x, y, props=None, assets=None):
        super().__init__(x, y, props or {}, assets)
        self.state = 'warn'
        self.clock = 0.0
        self.target = pygame.Rect(x, y, 24, 80)
        self.turn = 0

    @property
    def phase(self):
        return max(1, min(3, 1 + (self.max_hp - self.hp) * 3 // max(1, self.max_hp)))

    def can_be_hit(self, player):
        return self.active and self.state == 'recover' and not self.flash.active

    def update(self, dt, player, tilemap):
        self.flash.update(dt)
        if not self.active:
            return
        self.clock += dt
        if self.state == 'warn':
            # El objetivo deja de seguir a Pix antes del golpe: siempre hay evasión.
            if self.clock < self.WARN_TIME * .55:
                width = (24, 70, 100)[self.phase-1]
                self.target = pygame.Rect(player.rect.centerx-width//2, 208, width, 80)
            if self.clock >= self.WARN_TIME:
                self.state, self.clock = 'attack', 0.0
        elif self.state == 'attack':
            if self.phase == 2:
                self.target.x += round(self.DRAG_SPEED*dt*(1 if self.turn % 2 == 0 else -1))
            if self.clock >= self.ATTACK_TIME:
                self.state, self.clock = 'recover', 0.0
                self.rect.midbottom = (self.target.centerx, 288)
                self.pos.update(self.rect.topleft)
        elif self.clock >= self.RECOVER_TIME:
            self.state, self.clock = 'warn', 0.0
            self.turn += 1

    def attack_rect(self):
        return self.target if self.active and self.state == 'attack' else None

    def take_hit(self, damage):
        if self.state == 'recover' and not self.flash.active:
            super().take_hit(damage)

    def draw(self, surface, offset):
        # La presentación nativa usa la fuente original de Cursor.
        if self.active:
            color = '#FF627B' if self.state == 'attack' else '#FFD18A'
            pygame.draw.rect(surface, color, self.target.move(-offset[0], -offset[1]), 1)
