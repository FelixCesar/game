"""El Grupo Familiar: verificar originales rompe el escudo de reenvíos."""
from niveles._13_whatsapp import config as cfg
import pygame

from general.entities.bosses.boss_base import BossBase


class FamilyGroup(BossBase):
    DAMAGE = cfg.FAMILIA_GRUPO_DANO
    NAME = cfg.FAMILIA_GRUPO_NOMBRE
    SIZE = cfg.FAMILIA_GRUPO_TAMANO
    HP = cfg.FAMILIA_GRUPO_VIDA
    WARN_TIME, ATTACK_TIME, REST_TIME = cfg.FAMILIA_GRUPO_AVISO_TIEMPO, cfg.FAMILIA_GRUPO_ATAQUE_TIEMPO, cfg.FAMILIA_GRUPO_DESCANSO_TIEMPO
    VERIFIED_TIME = cfg.FAMILIA_GRUPO_VERIFICADO_TIEMPO
    HITS_PER_ORIGINAL = cfg.FAMILIA_GRUPO_GOLPES_POR_ORIGINAL

    def __init__(self, x, y, props=None, assets=None):
        super().__init__(x, y, props or {}, assets)
        self.state = 'warn'
        self.clock = 0.0
        self.verified = 0.0
        self.round_hits = 0
        self.original_ready = False
        self.turn = 0
        self.damage = 0
        self.target = pygame.Rect(2420, 276, 440, 12)

    @property
    def phase(self):
        return max(1, min(3, 1 + (self.max_hp - self.hp) * 3 // max(1, self.max_hp)))

    def activate(self):
        super().activate()
        self.damage = cfg.FAMILIA_GRUPO_DANO

    def verify(self):
        if not self.active or self.verified > 0 or not self.original_ready:
            return False
        self.verified = self.VERIFIED_TIME
        self.round_hits = 0
        self.original_ready = False
        return True

    def can_be_hit(self, player):
        return self.active and self.verified > 0 and self.round_hits < self.HITS_PER_ORIGINAL and not self.flash.active

    def take_hit(self, damage):
        if self.can_be_hit(None):
            super().take_hit(damage)
            self.round_hits += 1

    def update(self, dt, player, tilemap):
        self.flash.update(dt)
        if not self.active:
            return
        if self.verified > 0:
            self.verified = max(0, self.verified-dt)
            self.damage = 0
            self.state, self.clock = 'rest', 0.0
            if self.verified == 0:
                self.state = 'warn'
                self.turn += 1
            return
        self.damage = cfg.FAMILIA_GRUPO_DANO
        self.clock += dt
        if self.state == 'warn':
            if self.clock < self.WARN_TIME*.55:
                self.target = (pygame.Rect(2420, 276, 440, 12) if self.turn % 2 == 0
                               else pygame.Rect(player.rect.centerx-18, 202, 36, 86))
            if self.clock >= self.WARN_TIME:
                self.state, self.clock = 'attack', 0.0
        elif self.state == 'attack' and self.clock >= self.ATTACK_TIME:
            self.state, self.clock = 'rest', 0.0
            self.original_ready = True
        elif self.state == 'rest' and self.clock >= self.REST_TIME:
            self.turn += 1
            self.original_ready = False
            self.state, self.clock = 'warn', 0.0

    def attack_rect(self):
        return self.target if self.active and not self.verified and self.state == 'attack' else None
