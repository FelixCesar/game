"""Intrusión de interfaz: aviso fijo y pequeño; pausar el vídeo no la detiene."""
from niveles._14_youtube import config as cfg
from general.entities.enemies.enemy import Enemy


class IntrusiveWindow(Enemy):
    DAMAGE = cfg.INTRUSIVA_VENTANA_DANO
    SIZE = cfg.INTRUSIVA_VENTANA_TAMANO
    HP = cfg.INTRUSIVA_VENTANA_VIDA
    REST = cfg.INTRUSIVA_VENTANA_DESCANSO
    WARNING = cfg.INTRUSIVA_VENTANA_ADVERTENCIA
    ATTACK = cfg.INTRUSIVA_VENTANA_ATAQUE
    RECOVERY = cfg.INTRUSIVA_VENTANA_RECUPERACION
    RANGE_Y = cfg.INTRUSIVA_VENTANA_RANGO_Y

    def __init__(self,x,y,props=None,assets=None):
        super().__init__(x-self.SIZE[0]/2,y-self.SIZE[1],props or {},assets)
        self.home=self.rect.copy();self.state='hidden';self.clock=0.0
        self.damage=0;self.sheltered=False

    def change(self,state):
        self.state=state;self.clock=0.0

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap);self.damage=0
        if not self.alive:return
        if self.state=='hidden' and (self.sheltered or abs(player.rect.bottom-self.home.bottom)>self.RANGE_Y):return
        self.clock+=dt
        if self.state=='hidden' and self.clock>=self.REST:
            self.rect.midbottom=(max(36,min(tilemap.width-36,player.rect.centerx)),player.rect.bottom)
            self.pos.update(self.rect.topleft);self.change('warn')
        elif self.state=='warn' and self.clock>=self.WARNING:self.change('attack')
        elif self.state=='attack':
            self.damage=cfg.INTRUSIVA_VENTANA_DANO
            if self.clock>=self.ATTACK:self.change('recover');self.damage=0
        elif self.state=='recover' and self.clock>=self.RECOVERY:
            self.rect=self.home.copy();self.pos.update(self.rect.topleft);self.change('hidden')
        self.damage=cfg.INTRUSIVA_VENTANA_DANO if self.state=='attack' else 0

    def can_be_hit(self,player):
        return self.alive and self.state!='hidden' and not self.flash.active

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage);self.damage=0;self.change('recover')
