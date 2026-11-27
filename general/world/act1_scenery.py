"""Decorados suspendidos del acto 1: movimiento visual sin colisiones."""
import math

import pygame

from general.core.assets import Assets


class Act1Scenery:
    SPACING = 480
    FIRST_ANCHOR = 240
    SWAY = 2.0
    SWAY_SPEED = 1.3

    def __init__(self, assets: Assets) -> None:
        source = assets.image('art/castillo/terreno_fuente_v1.png')
        self.stone = source.subsurface((116,107,513,513))
        source = assets.image('art/pradera/terreno_fuente_v2.png')
        self.wood = source.subsurface((1172,702,184,43))
        self.scaled = {}
        self.size = None

    def draw(self, surface: pygame.Surface, level_id: str, offset: tuple,
             width: int, time: float, reduced: bool, *, view_width: int = 480,
             ceiling: int = 70) -> None:
        if level_id not in ('missing','sandbox'):
            return
        if self.size != surface.get_size():
            self.scaled.clear()
            self.size = surface.get_size()
        scale = surface.get_width()/view_width
        def point(x,y):
            return round((x-offset[0])*scale),round((y-offset[1])*scale)
        def line(color,a,b,thickness=1):
            pygame.draw.line(surface,color,point(*a),point(*b),max(1,round(thickness*scale)))
        def box(color,x,y,w,h):
            pygame.draw.rect(surface,color,(*point(x,y),max(1,round(w*scale)),max(1,round(h*scale))))
        for index,x in enumerate(range(self.FIRST_ANCHOR,width,self.SPACING)):
            if not offset[0]-70<x<offset[0]+view_width+70:
                continue
            phase = index*1.7
            sway = 0 if reduced else math.sin(time*self.SWAY_SPEED+phase)*self.SWAY
            top = ceiling
            bottom = ceiling+48+(index%3)*12
            if level_id=='missing':
                # Eslabones con anclaje fijo y extremo oscilante, siempre detrás del terreno.
                for y in range(top,bottom,4):
                    dx = sway*(y-top)/(bottom-top)
                    box('#353345',x+dx-1,y,3,4)
                    box('#847763',x+dx,y,1,2)
                cx = x+sway
                box('#25283A',cx-7,bottom-2,14,21)
                box('#A89067',cx-6,bottom-1,12,2)
                box('#70634F',cx-5,bottom+1,10,14)
                box('#365662',cx-4,bottom+2,8,11)
                box('#77B1B1',cx-2,bottom+4,4,8)
                box('#C1CEB3',cx-1,bottom+5,2,5)
                for bar in (-4,0,4):line('#544F4B',(cx+bar,bottom+1),(cx+bar,bottom+15))
                box('#A89067',cx-5,bottom+15,10,2)
            else:
                # Dos cuerdas y un decorado texturado, por encima de las rutas de salto.
                for side in (-1,1):
                    line('#302B32',(x+side*20,top),(x+side*20+sway,bottom),2)
                    line('#8A7960',(x+side*20,top),(x+side*20+sway,bottom))
                key = surface.get_size()
                if key not in self.scaled:
                    panel = pygame.transform.scale(self.stone,(max(1,round(44*scale)),max(1,round(24*scale))))
                    panel = panel.copy()
                    panel.fill((133,139,155),special_flags=pygame.BLEND_RGB_MULT)
                    beam = pygame.transform.scale(self.wood,(max(1,round(52*scale)),max(1,round(5*scale))))
                    self.scaled[key] = panel,beam
                panel,beam = self.scaled[key]
                surface.blit(panel,point(x-22+sway,bottom))
                surface.blit(beam,point(x-26+sway,bottom+24))
                line('#5E5351',(x-20+sway,bottom+2),(x+20+sway,bottom+22),2)
                line('#9B886A',(x-20+sway,bottom+2),(x+20+sway,bottom+22))
                for side in (-1,1):
                    box('#B09B76',x+side*20+sway-1,bottom+23,2,2)
