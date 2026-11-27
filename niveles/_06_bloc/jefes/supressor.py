"""El Supresor protege la última letra; su borrador queda expuesto tras atacar."""
from niveles._06_bloc import config as cfg
import pygame
from general.core.timer import Timer
from general.entities.bosses.boss_base import BossBase
from niveles._08_word.enemigos.correction_mark import CorrectionMark


class InkBolt(CorrectionMark):
    DAMAGE = cfg.TINTA_PROYECTIL_DANO
    SPEED = cfg.TINTA_PROYECTIL_VELOCIDAD
    def draw(self,surface,offset):
        rect=self.rect.move(-offset[0],-offset[1])
        pygame.draw.ellipse(surface,'#40245F',rect)
        pygame.draw.line(surface,'#8A55C8',rect.midleft,rect.midright,2)


class Supressor(BossBase):
    DAMAGE = cfg.SUPRESOR_DANO
    NAME = cfg.SUPRESOR_NOMBRE
    SIZE = cfg.SUPRESOR_TAMANO
    HP = cfg.SUPRESOR_VIDA
    WALK_SPEED = cfg.SUPRESOR_CAMINAR_VELOCIDAD
    ATTACK_TIME = cfg.SUPRESOR_ATAQUE_TIEMPO
    IMPACT_AT = cfg.SUPRESOR_IMPACTO_INSTANTE

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.damage=0;self.armed=False
        self.landing_y=float(y)
        self.state='idle';self.state_age=0.0
        self.timer=Timer(cfg.SUPRESOR_INICIAL_ESPERA);self.timer.start()
        self.walk_time=0.0;self.moving=False;self.walking_back=False
        self.attack_fired=False;self.next_facing=self.facing
        self.patrol_min=float(props.get('patrol_min',x-128))
        self.patrol_max=float(props.get('patrol_max',x))

    def summon(self):
        if self.armed:return False
        self.armed=True;self.activate();self.damage=0
        self.pos.y=-96;self.rect.y=-96;self.vel.y=0
        self._enter('arrival',0)
        return True

    def _enter(self,state,duration):
        self.state=state;self.state_age=0.0;self.timer.start(duration)
        self.moving=False
        if state=='attack':self.attack_fired=False

    def can_be_hit(self,player):
        return self.armed and self.state=='recover' and not self.flash.active

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage)
        if self.alive:self._enter('hurt',cfg.SUPRESOR_HERIDA_TIEMPO)

    def attack_rect(self):
        if not self.armed or self.state!='attack' or not self.IMPACT_AT<=self.state_age<=cfg.SUPRESOR_IMPACTO_FIN:return None
        left=self.rect.left-24 if self.facing<0 else self.rect.left
        return pygame.Rect(left,self.rect.top,self.rect.w+24,self.rect.h)

    def draw(self,surface,offset):
        if not self.armed:return
        rect=self.rect.move(-offset[0],-offset[1]);surface.fill('#302141',rect)
        pygame.draw.rect(surface,'#7F56AD',rect,2)
        pygame.draw.line(surface,'#FFF1CC',rect.midleft,rect.center,2)

    def _shoot(self,player):
        origin=(self.rect.left-4 if self.facing<0 else self.rect.right+4,self.rect.centery)
        direction=pygame.Vector2(player.rect.center)-origin
        direction=direction.normalize() if direction.length_squared() else pygame.Vector2(self.facing,0)
        for angle in ((-12,12) if self.hp<=2 else (0,)):
            self.spawned.append(InkBolt(origin,direction.rotate(angle)))
        self.attack_fired=True

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        self.damage=cfg.SUPRESOR_DANO if self.armed and self.state not in ('arrival','land') else 0;self.moving=False
        if not self.active or not self.armed or not self.alive:return
        self.state_age+=dt;self.timer.update(dt)
        if self.state=='arrival':
            self.vel.y=min(cfg.SUPRESOR_CAIDA_VELOCIDAD,self.vel.y+cfg.SUPRESOR_CAIDA_ACELERACION*dt)
            self.pos.y=min(self.landing_y,self.pos.y+self.vel.y*dt)
            self.rect.y=round(self.pos.y)
            if self.pos.y>=self.landing_y:
                self.vel.y=0;self._enter('land',cfg.SUPRESOR_ATERRIZAJE_TIEMPO)
            return
        if self.state=='idle':
            dx=player.rect.centerx-self.rect.centerx
            facing=-1 if dx<0 else 1
            if facing!=self.facing:
                self.next_facing=facing;self._enter('turn',cfg.SUPRESOR_GIRO_TIEMPO)
                return
            direction=facing if abs(dx)>cfg.SUPRESOR_MAXIMO_DISTANCIA else -facing if abs(dx)<cfg.SUPRESOR_MINIMO_DISTANCIA else 0
            before=self.pos.x
            if direction:
                self.move_x(direction*self.WALK_SPEED*dt,tilemap)
                self.pos.x=max(self.patrol_min,min(self.pos.x,self.patrol_max))
                self.rect.x=round(self.pos.x)
            self.moving=abs(self.pos.x-before)>1e-6
            self.walking_back=direction*self.facing<0
            if self.moving:self.walk_time+=dt
        # La orientación se conserva durante anticipación, impacto y recuperación.
        if self.state=='attack' and not self.attack_fired and self.state_age>=self.IMPACT_AT:
            self._shoot(player)
        if self.timer.active:return
        if self.state=='idle':self._enter('warn',cfg.SUPRESOR_ADVERTENCIA_TIEMPO)
        elif self.state=='turn':
            self.facing=self.next_facing;self._enter('idle',cfg.SUPRESOR_REPOSO_TRAS_GIRO)
        elif self.state=='warn':self._enter('attack',self.ATTACK_TIME)
        elif self.state=='attack':self._enter('recover',cfg.SUPRESOR_RECUPERACION_TIEMPO)
        else:self._enter('idle',cfg.SUPRESOR_REPOSO_TIEMPO)
