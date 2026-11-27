"""Archivo Corrupto: el núcleo se restaura con Clip, no con la espada."""
from niveles._10_papelera import config as cfg
import pygame
from general.core.timer import Timer
from general.entities.bosses.boss_base import BossBase
from niveles._08_word.enemigos.correction_mark import CorrectionMark


class FileShard(CorrectionMark):
    DAMAGE = cfg.ARCHIVO_FRAGMENTO_DANO
    SPEED = cfg.ARCHIVO_FRAGMENTO_VELOCIDAD
    LIFE = cfg.ARCHIVO_FRAGMENTO_PERSISTENCIA

    def draw(self,surface,offset):
        rect=self.rect.move(-offset[0],-offset[1])
        pygame.draw.polygon(surface,'#E8D9B8',(rect.topleft,(rect.right-3,rect.top),
                            (rect.right-1,rect.top+2),rect.bottomright,rect.bottomleft))
        pygame.draw.line(surface,'#607EA5',(rect.left+1,rect.top+3),(rect.right-2,rect.top+3),2)
        pygame.draw.line(surface,'#FFE2A7',(rect.right-3,rect.top),(rect.right-3,rect.top+2))


class CorruptFile(BossBase):
    DAMAGE = cfg.CORRUPTO_ARCHIVO_DANO
    NAME = cfg.CORRUPTO_ARCHIVO_NOMBRE
    SIZE = cfg.CORRUPTO_ARCHIVO_TAMANO
    HP = cfg.CORRUPTO_ARCHIVO_VIDA
    INVULNERABLE = cfg.CORRUPTO_ARCHIVO_INVULNERABLE
    IDLE = cfg.CORRUPTO_ARCHIVO_REPOSO
    WARNING = cfg.CORRUPTO_ARCHIVO_ADVERTENCIA
    ATTACK = cfg.CORRUPTO_ARCHIVO_ATAQUE
    IMPACT = cfg.CORRUPTO_ARCHIVO_IMPACTO
    RECOVERY = cfg.CORRUPTO_ARCHIVO_RECUPERACION

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.state='idle';self.state_age=0.0;self.damage=0
        self.timer=Timer(self.IDLE);self.timer.start()
        self.fired=False;self.walk_time=0.0;self.moving=False;self.salvo=0

    @property
    def recovery_duration(self):return self.RECOVERY if self.hp>2 else 2.6

    @property
    def core_rect(self):
        rect=pygame.Rect(0,0,20,20)
        rect.center=(self.rect.centerx+self.facing*2,self.rect.bottom-22)
        return rect

    @property
    def shell_rect(self):return self.rect.inflate(28,0)

    def blocker(self):
        return self.shell_rect if self.active and self.alive and self.state!='stagger' else None

    def can_be_hit(self,player):return False

    def _enter(self,state,duration):
        self.state=state;self.state_age=0;self.timer.start(duration);self.moving=False
        if state=='attack':self.fired=False
        self.damage=0 if state in ('recover','stagger') else cfg.CORRUPTO_ARCHIVO_DANO

    def restore_core(self,player):
        if not (self.active and self.alive and self.state=='recover' and player.clipping
                and player.rect.inflate(0,12).colliderect(self.core_rect)):
            return False
        self.hp-=1;self.flash.start();self.alive=self.hp>0
        self._enter('stagger',.85)
        return True

    def _shoot(self,player):
        origin=(self.rect.left-4 if self.facing<0 else self.rect.right+4,self.rect.centery+5)
        direction=pygame.Vector2(player.rect.center)-origin
        direction.x=self.facing*max(1,abs(direction.x))
        direction=direction.normalize()
        for angle in ((-20,0,20) if self.hp<=2 else (-12,12)):
            self.spawned.append(FileShard(origin,direction.rotate(angle)))
        self.fired=True

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap);self.moving=False
        if not self.active or not self.alive:self.damage=0;return
        self.state_age+=dt;self.timer.update(dt)
        if self.state=='idle':
            dx=player.rect.centerx-self.rect.centerx
            self.facing=-1 if dx<0 else 1
            if abs(dx)>110:
                before=self.pos.x;self.move_x(self.facing*28*dt,tilemap)
                self.pos.x=max(self.patrol_min,min(self.pos.x,self.patrol_max));self.rect.x=round(self.pos.x)
                self.moving=abs(self.pos.x-before)>1e-6
                if self.moving:self.walk_time+=dt
        if self.state=='attack' and not self.fired and self.state_age>=self.IMPACT:self._shoot(player)
        if self.timer.active:return
        if self.state=='idle':
            self.salvo=0;self._enter('warn',self.WARNING if self.hp>2 else .75)
        elif self.state in ('warn','reload'):self._enter('attack',self.ATTACK)
        elif self.state=='attack':
            if self.hp<=2 and self.salvo==0:
                self.salvo=1;self._enter('reload',.7)
            else:self._enter('recover',self.recovery_duration)
        elif self.state=='stagger' and self.shell_rect.colliderect(player.rect):self.timer.start(.1)
        else:self._enter('idle',self.IDLE)

    def draw(self,surface,offset):
        rect=self.rect.move(-offset[0],-offset[1]);surface.fill('#344E72',rect)
        pygame.draw.rect(surface,'#B1BAC1',rect,2)
        for x in (rect.left+9,rect.right-13):surface.fill('#F4CB6A',(x,rect.top+9,5,3))
        if self.state=='recover':pygame.draw.circle(surface,'#87E7C7',self.core_rect.move(-offset[0],-offset[1]).center,8)
        if self.blocker():pygame.draw.rect(surface,'#70A2B3',self.shell_rect.move(-offset[0],-offset[1]),1)
