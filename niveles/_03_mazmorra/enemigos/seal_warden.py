"""Carcelero de sellos: su cadena puede ser atraída por el eco de Pix."""
from niveles._03_mazmorra import config as cfg
import pygame
from general.entities.enemies.enemy import Enemy


class SealWarden(Enemy):
    DAMAGE = cfg.SELLO_CUSTODIO_DANO
    SIZE = cfg.SELLO_CUSTODIO_TAMANO
    HP = cfg.SELLO_CUSTODIO_VIDA
    SPEED, SIGHT = cfg.SELLO_CUSTODIO_VELOCIDAD, cfg.SELLO_CUSTODIO_VISION
    WARN_TIME, STRIKE_TIME, REST_TIME = cfg.SELLO_CUSTODIO_AVISO_TIEMPO, cfg.SELLO_CUSTODIO_GOLPE_TIEMPO, cfg.SELLO_CUSTODIO_DESCANSO_TIEMPO

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.state,self.clock = 'patrol',0.0
        self.decoy = None
        self.target = self.rect.copy()

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        self.clock += dt
        target = self.decoy if self.decoy is not None else player.rect
        if self.state == 'patrol':
            self.walk(dt,self.SPEED,tilemap)
            if abs(target.centerx-self.rect.centerx)<self.SIGHT and abs(target.bottom-self.rect.bottom)<80:
                self.target = pygame.Rect(target.centerx-18,target.bottom-22,36,22)
                self.facing = 1 if target.centerx>=self.rect.centerx else -1
                self.state,self.clock = 'warn',0.0
        elif self.state == 'warn':
            if self.decoy is not None and self.clock<self.WARN_TIME-.15:
                self.target = pygame.Rect(self.decoy.centerx-18,self.decoy.bottom-22,36,22)
                self.facing = 1 if self.decoy.centerx>=self.rect.centerx else -1
            if self.clock>=self.WARN_TIME:self.state,self.clock = 'strike',0.0
        elif self.state == 'strike' and self.clock>=self.STRIKE_TIME:
            self.state,self.clock = 'rest',0.0
        elif self.state == 'rest' and self.clock>=self.REST_TIME:
            self.state,self.clock = 'patrol',0.0

    def attack_rect(self):
        return self.target if self.state == 'strike' else None

    def can_be_hit(self,player):
        return self.state != 'strike' and not self.flash.active
