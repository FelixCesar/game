"""Tres lugares diferentes dentro de la reproducción, con apoyos físicos móviles."""
import pygame
from general.world.tilemap import Tilemap,MapObject

TABS=('archivo','anuncio','directo')
FLAGS={name:'video_v2_frame:'+name for name in TABS}
ANCHORS={
    'archivo':{'start':(112,352),'end':(848,192)},
    'anuncio':{'start':(112,672),'end':(576,192)},
    'directo':{'start':(112,480),'end':(496,160)},
}
GOALS={'archivo':pygame.Rect(784,160,32,32),
       'anuncio':pygame.Rect(512,160,32,32),
       'directo':pygame.Rect(528,128,32,32)}
PAD_POINTS={
    'archivo':((112,352),(160,320),(352,224),(608,160),(816,192)),
    'anuncio':((112,672),(256,608),(496,544),(224,416),(224,288),(544,192)),
    'directo':((112,480),(352,448),(608,256),(544,160)),
}


class VideoPlatform:
    def __init__(self,rect,delta,travel):
        self.start=pygame.Rect(rect);self.rect=self.start.copy()
        self.delta=pygame.Vector2(delta);self.travel=travel

    def update(self,time):
        phase=(time/self.travel)%2
        progress=phase if phase<=1 else 2-phase
        self.rect.topleft=(round(self.start.x+self.delta.x*progress),
                           round(self.start.y+self.delta.y*progress))


class VideoMap(Tilemap):
    def __init__(self,cols,rows,layers,objects,moving):
        super().__init__(cols,rows,layers,objects)
        self.moving=moving
        self.video_dt=0.0;self.video_paused=False

    def tiles_in(self,layer,rect):
        out=super().tiles_in(layer,rect)
        if layer=='platforms':out.extend(p.rect.copy() for p in self.moving if p.rect.colliderect(rect))
        return out


def video_map(tab):
    cols,rows={'archivo':(60,24),'anuncio':(40,44),'directo':(60,34)}[tab]
    layers={name:[[None]*cols for _ in range(rows)]
            for name in ('solid','platforms','glitch_walls','hazards')}
    for row in range(rows):
        for col in (0,cols-1):layers['solid'][row][col]=True
    floor={'archivo':352,'anuncio':672,'directo':512}[tab]
    for row in range(floor//16,rows):layers['solid'][row]=[True]*cols
    platforms={
        'archivo':((160,320,64),(352,224,160),(480,192,96),(608,160,128),(800,192,192)),
        'anuncio':((192,640,96),(256,608,96),(496,544,128),(432,512,128),
                   (352,480,96),(288,448,96),(224,416,128),(224,288,128),
                   (320,256,96),(416,224,96),(512,192,160)),
        'directo':((144,480,224),(352,448,128),(608,256,192),(704,224,96),
                   (640,192,128),(544,160,128)),
    }[tab]
    for x,y,width in platforms:
        for col in range((x-width//2)//16,(x+width//2)//16):layers['platforms'][y//16][col]=True
    moving={
        'archivo':[VideoPlatform((208,320,96,16),(0,-96),2)],
        'anuncio':[VideoPlatform((304,576,96,16),(128,0),2),
                   VideoPlatform((80,384,96,16),(0,-96),2)],
        'directo':[VideoPlatform((400,416,96,16),(0,-160),3)],
    }[tab]
    start=ANCHORS[tab]['start']
    objects=[MapObject('player_spawn','',pygame.Rect(start[0]-5,start[1]-14,10,14))]
    for x,y in ANCHORS[tab].values():
        objects.append(MapObject('checkpoint','',pygame.Rect(x-8,y-16,16,16)))
    if tab=='directo':objects.append(MapObject('exit','',pygame.Rect(576,112,32,48),{'target':'desktop'}))
    return VideoMap(cols,rows,layers,objects,moving)
