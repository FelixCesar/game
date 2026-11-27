"""La señal vive en la interfaz: silenciarla permite un solo golpe."""
from niveles._14_youtube import config as cfg
import pygame
from niveles._14_youtube.jefes.ghost_tab import GhostTab


class VideoGhost(GhostTab):
    DAMAGE = cfg.VIDEO_FANTASMA_DANO
    def __init__(self):
        super().__init__(650,124)
        self.damage=0

    def activate(self):
        super().activate();self.damage=0

    def update(self,dt,player,tilemap):
        self.flash.update(dt)
        if not self.active or not self.alive:return
        before=self.clock;self.clock+=dt
        if self.state=='warn':
            if before<self.WARN_TIME*.55:
                x=max(352,min(764,player.rect.centerx-18))
                self.target=(pygame.Rect(x,64,36,96) if self.turn%2==0 else
                             pygame.Rect(352,150,448,10))
            if self.clock>=self.WARN_TIME:
                self.state,self.clock='attack',0
        elif self.state=='attack' and self.clock>=self.ATTACK_TIME:
            self.state,self.clock='listen',0
        elif ((self.state=='listen' and self.clock>=self.LISTEN_TIME) or
              (self.state=='muted' and self.clock>=self.MUTED_TIME)):
            self.turn+=1;self.state,self.clock='warn',0
        self.damage=cfg.VIDEO_FANTASMA_DANO * int(self.state=='attack')

    def take_hit(self,damage):
        super().take_hit(damage)
        if not self.alive:self.damage=0;self.active=False
