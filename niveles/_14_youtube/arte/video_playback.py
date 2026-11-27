"""Reloj del contenido, independiente de Pix, la interfaz y la pausa del juego."""
from niveles._14_youtube import config as cfg


class VideoPlayback:
    CAPACITY = cfg.VIDEO_REPRODUCCION_CAPACIDAD
    RECHARGE = cfg.VIDEO_REPRODUCCION_REGENERACION
    MIN_START = cfg.VIDEO_REPRODUCCION_MINIMO_INICIO
    COOLDOWN = cfg.VIDEO_REPRODUCCION_RECARGA

    def __init__(self):
        self.time=0.0;self.reserve=self.CAPACITY
        self.paused=False;self.cooldown=0.0

    def toggle(self):
        if self.paused:
            self.resume();return True
        if self.cooldown>0 or self.reserve<self.MIN_START:return False
        self.paused=True;return True

    def resume(self):
        self.paused=False;self.cooldown=self.COOLDOWN

    def update(self,dt,*,safe):
        dt=max(0,dt)
        self.cooldown=max(0,self.cooldown-dt)
        frozen=min(dt,self.reserve) if self.paused else 0.0
        if self.paused:
            self.reserve=max(0,self.reserve-frozen)
            if self.reserve<=1e-8:self.resume()
        playing=dt-frozen
        self.time+=playing
        if safe and not self.paused:self.reserve=min(self.CAPACITY,self.reserve+self.RECHARGE*playing)
