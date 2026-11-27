"""Tres herramientas de Cursor disputan el marco del monitor."""
from niveles._15_umbral import config as cfg
import pygame
from niveles._15_umbral.jefes.cursor_boss import CursorBoss


class ThresholdCursor(CursorBoss):
    DAMAGE = cfg.UMBRAL_CURSOR_DANO
    HP = cfg.UMBRAL_CURSOR_VIDA
    WARN_TIME, ATTACK_TIME, RECOVER_TIME = cfg.UMBRAL_CURSOR_AVISO_TIEMPO, cfg.UMBRAL_CURSOR_ATAQUE_TIEMPO, cfg.UMBRAL_CURSOR_RECUPERACION_TIEMPO

    def __init__(self):
        super().__init__(320,176)
        self.damage=0;self.hit_used=False
        self.drag_x=0.0
        self.target=pygame.Rect(200,72,28,136)

    @property
    def phase(self):
        return max(1, min(3, 1 + (self.max_hp - self.hp) * 3 // max(1, self.max_hp)))

    def can_be_hit(self,player):
        return self.alive and super().can_be_hit(player) and not self.hit_used

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage);self.hit_used=True
        if not self.alive:self.damage=0;self.active=False

    def update(self,dt,player,tilemap):
        self.flash.update(dt)
        if not self.active or not self.alive:return
        before=self.clock;self.clock+=dt
        if self.state=='warn':
            self.rect.bottom=round(208-104*min(1,self.clock/.45))
            if before<self.WARN_TIME*.5:
                width=(28,80,112)[self.phase-1]
                x=max(16,min(464-width,player.rect.centerx-width//2))
                self.target=pygame.Rect(x,172 if self.phase==2 else 72,width,36 if self.phase==2 else 136)
            if self.clock>=self.WARN_TIME:
                self.state,self.clock='attack',0;self.drag_x=float(self.target.x)
        elif self.state=='attack':
            if self.phase==2:
                self.drag_x=max(16,min(384,self.drag_x+cfg.UMBRAL_CURSOR_ARRASTRE_VELOCIDAD*dt*(1 if self.turn%2==0 else -1)))
                self.target.x=round(self.drag_x)
            if self.clock>=self.ATTACK_TIME:
                self.state,self.clock='recover',0;self.hit_used=False
                self.rect.midbottom=(max(40,min(440,self.target.centerx)),208)
                self.pos.update(self.rect.topleft)
        elif self.clock>=self.RECOVER_TIME:
            self.state,self.clock='warn',0;self.turn+=1
        self.damage=cfg.UMBRAL_CURSOR_DANO * int(self.state=='attack')
