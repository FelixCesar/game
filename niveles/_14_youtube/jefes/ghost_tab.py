"""Pestaña Fantasma: localizar y silenciar la pestaña sonora abre un único golpe."""
from niveles._14_youtube import config as cfg
import pygame

from general.entities.bosses.boss_base import BossBase


class GhostTab(BossBase):
    DAMAGE = cfg.FANTASMA_PESTANA_DANO
    NAME = cfg.FANTASMA_PESTANA_NOMBRE
    SIZE = cfg.FANTASMA_PESTANA_TAMANO
    HP = cfg.FANTASMA_PESTANA_VIDA
    WARN_TIME, ATTACK_TIME, LISTEN_TIME, MUTED_TIME = cfg.FANTASMA_PESTANA_AVISO_TIEMPO, cfg.FANTASMA_PESTANA_ATAQUE_TIEMPO, cfg.FANTASMA_PESTANA_ESCUCHA_TIEMPO, cfg.FANTASMA_PESTANA_SILENCIADO_TIEMPO

    def __init__(self, x, y, props=None, assets=None):
        super().__init__(x, y, props or {}, assets)
        self.state, self.clock, self.turn = 'warn', 0.0, 0
        self.damage = 0
        self.hit_used = False
        self.target = pygame.Rect(x, 202, 36, 86)

    @property
    def audible_tab(self):
        return (self.turn*2+1)%3

    def activate(self):
        super().activate()
        self.damage = cfg.FANTASMA_PESTANA_DANO

    def mute(self, tab):
        if not self.active or self.state != 'listen' or tab != self.audible_tab:
            return False
        self.state, self.clock, self.hit_used = 'muted', 0.0, False
        self.damage = 0
        return True

    def can_be_hit(self, player):
        return self.active and self.state == 'muted' and not self.hit_used and not self.flash.active

    def take_hit(self, damage):
        if self.can_be_hit(None):
            super().take_hit(damage)
            self.hit_used = True

    def update(self, dt, player, tilemap):
        self.flash.update(dt)
        if not self.active:
            return
        self.clock += dt
        if self.state == 'warn':
            if self.clock < self.WARN_TIME*.55:
                self.target = (pygame.Rect(player.rect.centerx-18, 202, 36, 86) if self.turn%2 == 0
                               else pygame.Rect(2420, 276, 440, 12))
            if self.clock >= self.WARN_TIME:
                self.state, self.clock = 'attack', 0.0
        elif self.state == 'attack' and self.clock >= self.ATTACK_TIME:
            self.state, self.clock = 'listen', 0.0
        elif ((self.state == 'listen' and self.clock >= self.LISTEN_TIME)
              or (self.state == 'muted' and self.clock >= self.MUTED_TIME)):
            self.turn += 1
            self.state, self.clock, self.damage = 'warn', 0.0, cfg.FANTASMA_PESTANA_DANO

    def attack_rect(self):
        return self.target if self.active and self.state == 'attack' else None
