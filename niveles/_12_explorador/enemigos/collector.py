"""Recolector del Explorador: inspecciona, persigue y anuncia una garra corta."""
from niveles._12_explorador import config as cfg
import pygame
from general.entities.enemies.enemy import Enemy


class Collector(Enemy):
    DAMAGE = cfg.RECOLECTOR_DANO
    SIZE = cfg.RECOLECTOR_TAMANO
    HP = cfg.RECOLECTOR_VIDA
    PATROL_SPEED = cfg.RECOLECTOR_PATRULLA_VELOCIDAD
    CHASE_SPEED = cfg.RECOLECTOR_PERSECUCION_VELOCIDAD
    SIGHT = cfg.RECOLECTOR_VISION
    SCAN_TIME = cfg.RECOLECTOR_ESCANEO_TIEMPO
    WARN_TIME = cfg.RECOLECTOR_AVISO_TIEMPO
    ATTACK_TIME = cfg.RECOLECTOR_ATAQUE_TIEMPO
    RECOVER_TIME = cfg.RECOLECTOR_RECUPERACION_TIEMPO

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.state='patrol'
        self.clock=0.0
        self.walk_time=0.0
        self.lost_time=0.0

    def sees(self,player,tilemap):
        delta=pygame.Vector2(player.rect.center)-self.rect.center
        if abs(delta.x)>self.SIGHT or abs(player.rect.bottom-self.rect.bottom)>40:return False
        if delta.x*self.facing<0:return False
        steps=max(1,int(delta.length()/8))
        start=pygame.Vector2(self.rect.center)
        for i in range(1,steps):
            point=start+delta*(i/steps)
            box=pygame.Rect(round(point.x),round(point.y),1,1)
            if tilemap.solids_in(box) or tilemap.tiles_in('platforms',box):return False
        return True

    def change(self,state):
        self.state=state
        self.clock=0.0

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        if not self.alive:return
        self.clock+=dt
        visible=self.sees(player,tilemap)
        if self.state=='patrol':
            self.walk(dt,self.PATROL_SPEED,tilemap);self.walk_time+=dt
            if visible:self.change('scan')
        elif self.state=='scan':
            self.fall(dt,tilemap)
            if not visible:self.change('patrol')
            elif self.clock>=self.SCAN_TIME:
                self.lost_time=0
                self.change('chase')
        elif self.state=='chase':
            self.lost_time=0 if visible else self.lost_time+dt
            if self.lost_time>.6:self.change('patrol')
            elif abs(player.rect.centerx-self.rect.centerx)<30 and abs(player.rect.bottom-self.rect.bottom)<20:
                self.change('warn')
            else:
                self.facing=1 if player.rect.centerx>=self.rect.centerx else -1
                self.walk(dt,self.CHASE_SPEED,tilemap);self.walk_time+=dt
        else:
            self.fall(dt,tilemap)
            duration={'warn':self.WARN_TIME,'attack':self.ATTACK_TIME,'recover':self.RECOVER_TIME}[self.state]
            if self.clock>=duration:
                self.change({'warn':'attack','attack':'recover','recover':'patrol'}[self.state])
        self.damage=0 if self.state in ('scan','recover') else cfg.RECOLECTOR_DANO

    def attack_rect(self):
        if not self.alive or self.state!='attack':return None
        return pygame.Rect(self.rect.right if self.facing>0 else self.rect.left-18,self.rect.bottom-18,18,18)

    def can_be_hit(self,player):
        return self.alive and not self.flash.active

    def take_hit(self,damage):
        if not self.alive:return
        super().take_hit(damage)
        self.change('recover')
        self.damage=0
