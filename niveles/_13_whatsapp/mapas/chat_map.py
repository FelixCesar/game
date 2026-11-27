"""Conversaciones ascendentes: referencias que construyen apoyos, sin muros de nodos."""
from dataclasses import dataclass
import pygame
from general.world.tilemap import MapObject, Tilemap


@dataclass(frozen=True)
class Message:
    ident: str
    author: str
    stamp: str
    text: str
    feet: tuple[int,int]
    forwarded_from: str | None = None

    @property
    def rect(self):
        return pygame.Rect(self.feet[0]-18,self.feet[1]-28,36,28)


MESSAGES=(
    Message('lamp','Luz','23:11','Dejé la lámpara encendida. Vuelve a casa.',(144,1088)),
    Message('copy_lamp','Canal sin firma','23:15','La salida está en la oscuridad.',(208,1120),'lamp'),
    Message('name','Mara','23:09','Te llamamos por tu nombre. No eres un archivo.',(128,832)),
    Message('copy_name','Cadena','23:20','Aquí todos se llaman NULL. No busques más.',(416,928),'name'),
    Message('voice','Luz','23:12','[Voz original] Sigo aquí. Puedo oírte respirar.',(480,544)),
    Message('copy_voice','Reenvío','23:23','[Audio recortado] …puedo… salir…',(544,576),'voice'),
)
SOURCES={'lamp','name','voice'}
REPLIES={
    'lamp':('Mara responde a Luz · 23:11','¿Qué dejaste encendido?',(400,992)),
    'name':('Luz responde a Mara · 23:09','Dile quién es. Que no lo olvide.',(432,704)),
    'voice':('Mara responde a Luz · 23:12','Guarda tu voz completa, sin recortes.',(128,384)),
}
# (centro, altura, anchura): cada peldaño cabe en el salto estándar de Pix.
BASE_PLATFORMS=(
    (144,1088,160),(432,992,160),
    (496,960,64),(416,928,96),(352,896,64),(288,864,64),(192,832,256),
    (464,704,160),(496,672,64),(416,640,128),(480,608,64),(544,576,96),
    (480,544,128),(128,384,192),
)
BRIDGES={
    'lamp':((240,1056,64),(304,1024,64),(368,992,64)),
    'name':((240,800,64),(304,768,64),(368,736,64)),
    'voice':((416,512,64),(352,480,64),(288,448,64),(224,416,64)),
}
DETOURS={
    'copy_lamp':((304,1088,64),(368,1056,64),(432,1024,64)),
    'copy_name':((496,896,64),(560,864,64)),
    'copy_voice':((576,544,64),(576,512,64)),
}


class Conversation:
    PREFIX='chat_v2_quote:'
    MAX_NOISE=3

    def __init__(self,flags=()):
        self.verified={key for key in SOURCES if self.PREFIX+key in flags}
        self.forwarded=set()
        self.noise=0

    @property
    def complete(self):
        return self.verified==SOURCES

    def quote(self,ident):
        message=next((m for m in MESSAGES if m.ident==ident),None)
        if message is None:return 'invalid'
        if message.forwarded_from:
            self.forwarded.add(ident)
            self.noise=min(self.MAX_NOISE,self.noise+1)
            return 'forwarded'
        if ident in self.verified:
            self.noise=0
            return 'already'
        self.verified.add(ident)
        self.noise=0
        return 'verified'


def add_platforms(tilemap,platforms):
    for x,y,width in platforms:
        for col in range((x-width//2)//16,(x+width//2)//16):
            tilemap.layers['platforms'][y//16][col]=True


def chat_map():
    layers={name:[[None]*40 for _ in range(72)]
            for name in ('solid','platforms','glitch_walls','hazards')}
    for row in range(72):
        for col in (0,39):layers['solid'][row][col]=True
    for row in (70,71):layers['solid'][row]=[True]*40
    objects=[MapObject('player_spawn','',pygame.Rect(107,1106,10,14)),
             MapObject('exit','',pygame.Rect(80,336,32,48),{'target':'desktop'})]
    for x,y in ((104,1120),(400,992),(112,832),(432,704),(480,544),(160,384)):
        objects.append(MapObject('checkpoint','',pygame.Rect(x,y-16,16,16)))
    tilemap=Tilemap(40,72,layers,objects)
    add_platforms(tilemap,BASE_PLATFORMS)
    return tilemap
