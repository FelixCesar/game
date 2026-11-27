"""Tres voces mezcladas: reconocer una cita abre el núcleo tras cada ataque."""
from niveles._13_whatsapp import config as cfg
import pygame
from general.entities.bosses.boss_base import BossBase


class ConversationGroup(BossBase):
    DAMAGE = cfg.CONVERSACION_GRUPO_DANO
    NAME = cfg.CONVERSACION_GRUPO_NOMBRE
    SIZE = cfg.CONVERSACION_GRUPO_TAMANO
    HP = cfg.CONVERSACION_GRUPO_VIDA
    WARNING = cfg.CONVERSACION_GRUPO_ADVERTENCIA
    ATTACK = cfg.CONVERSACION_GRUPO_ATAQUE
    REST = cfg.CONVERSACION_GRUPO_DESCANSO
    OPEN_TIME = cfg.CONVERSACION_GRUPO_APERTURA_TIEMPO
    DRIFT_SPEED = cfg.CONVERSACION_GRUPO_DERIVA_VELOCIDAD
    SOURCES=('lamp','name','voice')
    REQUESTS = cfg.CONVERSACION_GRUPO_SOLICITUDES
    CARDS = cfg.CONVERSACION_GRUPO_TARJETAS

    def __init__(self):
        super().__init__(440,242,{})
        self.state='warn';self.clock=0.0;self.turn=0
        self.damage=0;self.target=pygame.Rect(32,276,576,12)

    @property
    def phase(self):
        # Las tres respuestas siguen siendo válidas al aumentar la vida del jefe.
        return max(1, min(3, 1 + (self.max_hp - self.hp) * 3 // max(1, self.max_hp)))

    @property
    def expected(self):return self.SOURCES[self.phase-1]

    def cards(self):
        return [(ident,pygame.Rect(x-32,250,64,38))
                for ident,x in zip(self.CARDS[self.phase-1],(128,288,448))]

    def quote(self,ident):
        if not self.active or not self.alive or self.state!='rest':return False
        self.clock=0.0
        if ident!=self.expected:
            self.state='warn';self.turn+=1
            return False
        self.state='exposed'
        return True

    def can_be_hit(self,player):
        return self.alive and self.active and self.state=='exposed' and not self.flash.active

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage)
        self.state='warn' if self.alive else 'dead';self.clock=0;self.turn+=1

    def update(self,dt,player,tilemap):
        if not self.alive or not self.active:return
        self.flash.update(dt);self.clock+=dt
        if self.state in ('warn','rest'):
            self.pos.x+=self.facing*self.DRIFT_SPEED*dt
            if not 384<=self.pos.x<=512:
                self.pos.x=max(384,min(512,self.pos.x));self.facing=-self.facing
            self.rect.x=round(self.pos.x)
        if self.state=='warn':
            if self.clock<=self.WARNING*.7:
                self.target=(pygame.Rect(player.rect.centerx-18,208,36,80)
                             if self.phase>=2 and self.turn%2 else pygame.Rect(32,276,576,12))
            if self.clock>=self.WARNING:self.state='attack';self.clock=0
        elif self.state=='attack' and self.clock>=self.ATTACK:
            self.state='rest';self.clock=0
        elif self.state in ('rest','exposed'):
            if self.clock>=(self.REST if self.state=='rest' else self.OPEN_TIME):
                self.state='warn';self.clock=0;self.turn+=1
        self.damage=cfg.CONVERSACION_GRUPO_DANO if self.state=='attack' else 0

    def attack_rect(self):
        if not self.alive or not self.active or self.state!='attack':return None
        if self.target.h>12:return self.target
        x=592-self.clock/self.ATTACK*560
        return pygame.Rect(round(x)-12,276,24,12)
