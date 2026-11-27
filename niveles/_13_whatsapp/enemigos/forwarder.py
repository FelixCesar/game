"""Mensajero de copias: se anticipa, duplica con presupuesto y embiste."""
from niveles._13_whatsapp import config as cfg
from general.entities.enemies.enemy import Enemy


class Forwarder(Enemy):
    DAMAGE = cfg.REENVIADOR_DANO
    SIZE = cfg.REENVIADOR_TAMANO
    HP = cfg.REENVIADOR_VIDA
    MAX_COPIES = cfg.REENVIADOR_MAXIMO_COPIAS
    IDLE_TIME = cfg.REENVIADOR_REPOSO_TIEMPO
    WARNING_TIME = cfg.REENVIADOR_ADVERTENCIA_TIEMPO
    SPLIT_TIME = cfg.REENVIADOR_SEPARACION_TIEMPO
    DURACION_IMPULSO = cfg.REENVIADOR_IMPULSO_TIEMPO
    RECOVER_TIME = cfg.REENVIADOR_RECUPERACION_TIEMPO
    WALK_SPEED = cfg.REENVIADOR_CAMINAR_VELOCIDAD
    VELOCIDAD_IMPULSO = cfg.REENVIADOR_IMPULSO_VELOCIDAD
    RANGE_Y = cfg.REENVIADOR_RANGO_Y

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.source=props['source']
        self.is_copy=bool(props.get('is_copy',False))
        if self.is_copy:self.hp=1
        self.state='idle'
        self.clock=self.walk_time=0.0
        self.copies=0
        self.damage=0

    def change(self,state):
        self.state=state;self.clock=0.0

    def quiet(self):
        self.alive=False;self.damage=0;self.spawned.clear()

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        if not self.alive:return
        self.damage=0
        if abs(player.rect.bottom-self.rect.bottom)>self.RANGE_Y:return
        self.clock+=dt
        if self.state=='idle':
            self.pos.x+=self.facing*self.WALK_SPEED*dt
            self.walk_time+=dt
            if self.clock>=self.IDLE_TIME:
                self.facing=1 if player.rect.centerx>self.rect.centerx else -1
                self.change('warn')
        elif self.state=='warn' and self.clock>=self.WARNING_TIME:
            if not self.is_copy and self.copies<self.MAX_COPIES:
                props={'source':self.source,'is_copy':True,
                       'patrol_min':self.patrol_min,'patrol_max':self.patrol_max}
                clone=Forwarder(self.rect.x,self.rect.y,props)
                clone.facing=-self.facing
                self.spawned.append(clone);self.copies+=1
            self.change('split')
        elif self.state=='split' and self.clock>=self.SPLIT_TIME:self.change('dash')
        elif self.state=='dash':
            self.damage=cfg.REENVIADOR_DANO
            self.pos.x+=self.facing*self.VELOCIDAD_IMPULSO*dt
            if self.clock>=self.DURACION_IMPULSO:
                self.change('recover');self.damage=0
        elif self.state=='recover' and self.clock>=self.RECOVER_TIME:self.change('idle')
        if not self.patrol_min<=self.pos.x<=self.patrol_max:
            self.pos.x=max(self.patrol_min,min(self.patrol_max,self.pos.x))
            self.facing=-self.facing
        self.rect.x=round(self.pos.x)

    def can_be_hit(self,player):
        return self.alive and not self.flash.active

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage)
        self.damage=0;self.change('recover')
