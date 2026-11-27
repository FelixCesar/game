"""Borrador de bastidores: fija un objetivo, cae y deja el soporte dañado."""
from niveles._04_bastidores import config as cfg
import math
import pygame
from general.entities.enemies.enemy import Enemy


class EraserDrone(Enemy):
    DAMAGE = cfg.BORRADOR_DRON_DANO
    SIZE = cfg.BORRADOR_DRON_TAMANO
    HP = cfg.BORRADOR_DRON_VIDA
    WARN_TIME, DIVE_TIME, REST_TIME = cfg.BORRADOR_DRON_AVISO_TIEMPO, cfg.BORRADOR_DRON_PICADO_TIEMPO, cfg.BORRADOR_DRON_DESCANSO_TIEMPO
    SIGHT = cfg.BORRADOR_DRON_VISION

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.home = pygame.Vector2(x,y)
        self.state,self.clock,self.damage = 'hover',0.0,0
        self.target = self.rect.copy()
        self.launch = self.home.copy()
        self.impact = None

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        self.clock += dt
        if self.state == 'hover':
            self.pos.y = self.home.y+math.sin(self.clock*3)*4
            if abs(player.rect.centerx-self.rect.centerx)<self.SIGHT:
                self.target = pygame.Rect(player.rect.centerx-10,player.rect.bottom-16,20,16)
                self.launch = self.pos.copy()
                self.state,self.clock = 'warn',0.0
        elif self.state == 'warn' and self.clock>=self.WARN_TIME:
            self.state,self.clock,self.damage = 'dive',0.0,cfg.BORRADOR_DRON_DANO
        elif self.state == 'dive':
            p = min(1,self.clock/self.DIVE_TIME)
            self.pos = self.launch.lerp(pygame.Vector2(self.target.topleft),p*p)
            if p>=1:
                self.impact = self.target.copy()
                self.state,self.clock,self.damage = 'rest',0.0,0
        elif self.state == 'rest':
            if self.clock>.6:self.pos = pygame.Vector2(self.target.topleft).lerp(self.home,min(1,(self.clock-.6)/.5))
            if self.clock>=self.REST_TIME:self.state,self.clock = 'hover',0.0
        self.rect.topleft = round(self.pos.x),round(self.pos.y)

    def can_be_hit(self,player):
        return self.state == 'rest' and not self.flash.active
