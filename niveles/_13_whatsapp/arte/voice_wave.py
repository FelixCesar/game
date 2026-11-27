"""Nota de voz: anticipación visible, barrido bajo y descanso."""
from niveles._13_whatsapp import config as cfg
import pygame


class VoiceWave:
    WARNING=1.0
    SPEED = cfg.VOZ_ONDA_VELOCIDAD
    DISTANCE=304.0
    REST=2.0
    HEIGHT = cfg.VOZ_ONDA_ALTO

    def __init__(self,origin,direction):
        self.origin=pygame.Vector2(origin)
        self.direction=direction
        self.state='warn'
        self.clock=0.0
        self.distance=0.0

    @property
    def hitbox(self):
        if self.state!='wave':return None
        return pygame.Rect(round(self.origin.x+self.direction*self.distance)-5,
                           round(self.origin.y)-self.HEIGHT,10,self.HEIGHT)

    def update(self,dt):
        remaining=max(0,dt)
        while remaining>0:
            duration=self.WARNING if self.state=='warn' else self.DISTANCE/self.SPEED if self.state=='wave' else self.REST
            step=min(remaining,max(0,duration-self.clock))
            self.clock+=step;remaining-=step
            if self.state=='wave':self.distance=min(self.DISTANCE,self.clock*self.SPEED)
            if self.clock>=duration-1e-9:
                self.state={'warn':'wave','wave':'rest','rest':'warn'}[self.state]
                self.clock=0.0
                self.distance=0.0
