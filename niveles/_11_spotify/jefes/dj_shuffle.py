"""DJ Shuffle: dos pulsos de aviso, ataque y pausa precisa en la mesa central."""
from niveles._11_spotify import config as cfg
import math
import pygame
from general.entities.bosses.boss_base import BossBase


class DJShuffle(BossBase):
    DAMAGE = cfg.DJ_ALEATORIO_DANO
    NAME = cfg.DJ_ALEATORIO_NOMBRE
    SIZE = cfg.DJ_ALEATORIO_TAMANO
    HP = cfg.DJ_ALEATORIO_VIDA
    INVULNERABLE = cfg.DJ_ALEATORIO_INVULNERABLE
    BEAT = cfg.DJ_ALEATORIO_PULSO
    PAUSE_WINDOW = cfg.DJ_ALEATORIO_PAUSA_VENTANA

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.clock=0.;self.start_beat=0;self.state='idle';self.damage=0;self.last_pause=-1
        self.arena_left=float(props['arena_left']);self.arena_right=float(props['arena_right'])
        self.pad=pygame.Rect(float(props['pad_x']),192,32,32)

    def activate(self):
        super().activate();self.start_beat=math.ceil(self.clock/(4*self.BEAT))*4

    @property
    def bar(self):return max(0,math.floor(self.clock/self.BEAT-self.start_beat)//4)

    @property
    def pattern(self):return self.bar%4

    @property
    def pause_open(self):
        elapsed=self.clock/self.BEAT-self.start_beat
        return (self.active and self.alive and elapsed>=0 and self.state=='open'
                and elapsed%4-3<=self.PAUSE_WINDOW/self.BEAT and self.last_pause!=self.bar)

    def zones(self):
        left=self.arena_left;right=self.arena_right;third=(right-left)/3
        lanes=(0,2) if self.hp<=2 and self.pattern==3 else ((0,),(2,),(1,),(0,))[self.pattern]
        return [pygame.Rect(round(left+lane*third+8),214,round(third-16),10) for lane in lanes]

    def try_pause(self,player):
        if not (self.pause_open and not player.dead and player.on_ground and not player.stun.active and self.pad.inflate(16,4).colliderect(player.rect)):return False
        self.last_pause=self.bar;self.hp-=1;self.alive=self.hp>0;self.state='stagger';self.flash.start()
        return True

    def can_be_hit(self,player):return False

    def blocker(self):return self.rect if self.active and self.alive else None

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap);self.damage=0
        if not self.active or not self.alive:return
        elapsed=self.clock/self.BEAT-self.start_beat
        if elapsed<0:self.state='idle';return
        phase=math.floor(elapsed)%4
        self.state='stagger' if self.last_pause==self.bar else 'warn' if phase<2 else 'attack' if phase==2 else 'open'

    def draw(self,surface,offset):
        rect=self.rect.move(-offset[0],-offset[1]);surface.fill('#1B423D',rect)
        pygame.draw.rect(surface,'#B69A62',rect,2)
        color='#87E7C7' if self.pause_open else '#E6BA6A'
        for x in (rect.x+11,rect.x+27):pygame.draw.rect(surface,color,(x,rect.y+10,6,8))
