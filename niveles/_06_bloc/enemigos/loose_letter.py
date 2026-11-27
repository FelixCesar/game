"""Letra suelta del Bloc de Notas: salta como una rana hacia Pix."""
from niveles._06_bloc import config as cfg

import settings as s
from general.core.timer import Timer
from general.entities.enemies.enemy import Enemy


class LooseLetter(Enemy):
    DAMAGE = cfg.SUELTOS_LETRA_DANO
    SPRITE = "letter"
    HP = cfg.LETRA_VIDA
    SIZE = cfg.SUELTOS_LETRA_TAMANO
    DEFEAT_TIME = cfg.SUELTOS_LETRA_DERROTA_TIEMPO
    GLYPHS = ('L', 'A', 'E', 'R', 'T')

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.glyph = 'L'
        self.hop = Timer(cfg.LETRA_SALTITO_INTERVALO)
        self.hop.start()
        self.on_ground=False
        self.air_time=0.0
        self.landing=Timer(.15)

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        self.hop.update(dt);self.landing.update(dt)
        was_grounded=self.on_ground
        if was_grounded and not self.hop.active:
            self.facing=1 if player.rect.centerx>self.rect.centerx else -1
            self.vel.update(self.facing*cfg.LETRA_SALTITO[0],cfg.LETRA_SALTITO[1])
            self.on_ground=False;self.air_time=0
            self.hop.start()
        if not self.on_ground:
            self.move_x(self.vel.x*dt,tilemap)
            self.air_time+=dt
        falling=self.vel.y>0
        self.fall(dt,tilemap)
        probe=self.rect.move(0,1)
        self.on_ground=self.vel.y==0 and bool(tilemap.solids_in(probe)+tilemap.tiles_in('platforms',probe))
        if self.on_ground:
            self.vel.x=0
            if not was_grounded and falling:self.landing.start()


    def fall(self,dt,tilemap):
        previous_bottom=self.rect.bottom
        self.vel.y=min(self.vel.y+s.GRAVEDAD*dt,s.VELOCIDAD_CAIDA_MAXIMA)
        self.pos.y+=self.vel.y*dt;self.rect.y=round(self.pos.y)
        # Una plataforma solo sostiene la letra si sus pies llegan desde arriba.
        platforms=[tile for tile in tilemap.tiles_in('platforms',self.rect) if previous_bottom<=tile.top]
        for tile in tilemap.solids_in(self.rect)+platforms:
            if self.vel.y>0 and self.rect.colliderect(tile):
                self.rect.bottom=tile.top;self.pos.y=self.rect.y;self.vel.y=0
