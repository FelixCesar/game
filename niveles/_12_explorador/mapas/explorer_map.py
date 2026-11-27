"""Salas del Explorador: conexiones de carpetas y retornos, sin nodos de campaña."""
import pygame
from general.world.tilemap import MapObject,Tilemap

ROOM_SIZE=(640,320)
ROOM_DATA={
    'inicio':((0,0),'Este equipo'),
    'documentos':((640,0),'Documentos'),
    'descargas':((1280,0),'Descargas'),
    'proyecto':((0,320),'Proyecto NULL'),
    'versiones':((640,320),'Versiones'),
    'origen':((1280,320),'Registro de origen'),
}
LINKS=(
    ('inicio','documentos',536,264),('inicio','descargas',312,264),
    ('documentos','inicio',48,264),('documentos','proyecto',536,200),
    ('descargas','inicio',48,264),('descargas','proyecto',536,264),
    ('proyecto','documentos',48,264),('proyecto','descargas',312,264),('proyecto','versiones',536,168),
    ('versiones','proyecto',48,264),('versiones','origen',536,264),('versiones','inicio',312,200),
    ('origen','versiones',48,264),
)


def explorer_map():
    layers={name:[[None]*120 for _ in range(40)] for name in ('solid','platforms','glitch_walls','hazards')}
    objects=[MapObject('player_spawn','',pygame.Rect(107,274,10,14))]
    layouts={
        'inicio':((14,14,8),),
        'documentos':((15,16,8),(25,14,13)),
        'descargas':((20,15,7),),
        'proyecto':((15,16,8),(24,14,6),(31,12,7)),
        'versiones':((12,16,4),(18,14,6)),
        'origen':((15,16,8),(24,14,6)),
    }
    for room,((ox,oy),label) in ROOM_DATA.items():
        cx,cy=ox//16,oy//16
        for row in (0,18,19):
            for col in range(40):layers['solid'][cy+row][cx+col]=True
        for row in range(18):
            for col in (0,39):layers['solid'][cy+row][cx+col]=True
        for col,row,width in layouts[room]:
            for x in range(col,col+width):layers['platforms'][cy+row][cx+x]=True
        if room in ('descargas','versiones'):
            for col in ((25,26) if room=='descargas' else (13,14,25,26)):
                layers['hazards'][cy+17][cx+col]=True
        objects.append(MapObject('checkpoint','',pygame.Rect(ox+104,oy+272,16,16)))
    for room,target,x,y in LINKS:
        ox,oy=ROOM_DATA[room][0]
        objects.append(MapObject('folder_portal','',pygame.Rect(ox+x,oy+y,32,24),{'room':room,'target':target}))
    ox,oy=ROOM_DATA['origen'][0]
    objects.append(MapObject('origin_document','',pygame.Rect(ox+432,oy+200,24,24)))
    for room,x,left,right in (('documentos',360,304,448),('descargas',480,448,576),('proyecto',440,400,576),('versiones',496,464,576)):
        ox,oy=ROOM_DATA[room][0]
        objects.append(MapObject('enemy','',pygame.Rect(ox+x,oy+266,20,22),
                                 {'kind':'collector','patrol_min':ox+left,'patrol_max':ox+right}))
    for ident,room,x,y in ((0,'descargas',352,224),(1,'documentos',352,224),(2,'proyecto',432,192)):
        ox,oy=ROOM_DATA[room][0]
        objects.append(MapObject('pickup','',pygame.Rect(ox+x,oy+y,12,12),{'kind':'fragment','pickup_id':ident}))
    objects.append(MapObject('exit','',pygame.Rect(32,240,32,48),{'target':'desktop'}))
    return Tilemap(120,40,layers,objects)
