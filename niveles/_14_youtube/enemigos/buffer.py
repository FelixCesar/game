"""Criatura del vídeo: su avance, carga y gravedad obedecen al reloj de la fuente."""
from niveles._14_youtube import config as cfg
from general.entities.enemies.enemy import Enemy


class Buffer(Enemy):
    DAMAGE = cfg.CARGA_DANO
    SIZE = cfg.CARGA_TAMANO
    HP = cfg.CARGA_VIDA
    SPEED = cfg.CARGA_VELOCIDAD
    VELOCIDAD_IMPULSO = cfg.CARGA_IMPULSO_VELOCIDAD
    WARNING = cfg.CARGA_ADVERTENCIA
    ATTACK = cfg.CARGA_ATAQUE
    RECOVERY = cfg.CARGA_RECUPERACION
    REACH = cfg.CARGA_ALCANCE

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.state='idle';self.clock=self.walk_time=0.0;self.damage=0

    def change(self,state):
        self.state=state;self.clock=0.0

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        self.damage=0
        if not self.alive or getattr(tilemap,'video_paused',False):return
        source_dt=getattr(tilemap,'video_dt',dt)
        if abs(player.rect.bottom-self.rect.bottom)>110:return
        self.clock+=source_dt
        if self.state=='idle':
            self.walk(source_dt,self.SPEED,tilemap);self.walk_time+=source_dt
            if abs(player.rect.centerx-self.rect.centerx)<self.REACH and abs(player.rect.bottom-self.rect.bottom)<28:
                self.facing=1 if player.rect.centerx>self.rect.centerx else -1
                self.change('warn')
        elif self.state=='warn':
            if self.clock>=self.WARNING:self.change('attack')
        elif self.state=='attack':
            self.damage=cfg.CARGA_DANO
            self.move_x(self.facing*self.VELOCIDAD_IMPULSO*source_dt,tilemap)
            self.pos.x=max(self.patrol_min,min(self.patrol_max,self.pos.x));self.rect.x=round(self.pos.x)
            if self.clock>=self.ATTACK:self.change('recover');self.damage=0
        elif self.clock>=self.RECOVERY:self.change('idle')

    def can_be_hit(self,player):return self.alive and not self.flash.active

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage);self.damage=0;self.change('recover')
