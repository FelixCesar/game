"""Cripta de tres cierres y bastidores en fuga: dos geometrías independientes."""
import pygame
from general.world.tilemap import MapObject,Tilemap


def act1_map(level_id):
    cols = 160 if level_id == 'missing' else 200
    layers = {name:[[None]*cols for _ in range(20)] for name in ('solid','platforms','glitch_walls','hazards')}
    for row in (18,19):layers['solid'][row] = [True]*cols
    for row in range(18):
        layers['solid'][row][0] = layers['solid'][row][-1] = True
    objects = [MapObject('player_spawn','',pygame.Rect(48,274,10,14))]
    def platform(col,row,width):
        for x in range(col,col+width):layers['platforms'][row][x] = True
    def obj(object_type,col,row,w=16,h=16,**props):
        objects.append(MapObject(object_type,'',pygame.Rect(col*16,row*16,w,h),props))
    if level_id == 'missing':
        for col,row,width in ((12,16,12),(50,16,7),(56,14,9),(63,12,10),
                              (86,16,7),(90,14,9),(100,16,8),(132,16,9),(138,14,9)):
            platform(col,row,width)
        for index,(col,row) in enumerate(((22,15),(68,11),(112,17))):
            obj('campaign_node',col,row,24,index=index)
            for y in range(18):layers['solid'][y][(index+1)*40] = True
        for col in (36,76,116):
            for row in range(8,18):layers['glitch_walls'][row][col] = True
        for col in range(24,29):layers['hazards'][17][col] = True
        for col in range(93,98):
            for row in (18,19):layers['solid'][row][col] = None
        for col in (30,61,109,139):obj('enemy',col,16,kind='seal_warden',patrol_min=(col-5)*16,patrol_max=(col+5)*16)
        checkpoints = (43,83,123,148)
        for index,(col,row) in enumerate(((20,14),(70,10),(143,13))):obj('pickup',col,row,12,12,kind='fragment',pickup_id=index)
        obj('exit',153,15,32,48,target='sandbox')
    else:
        for left,right in ((35,41),(72,79),(114,121),(151,158),(197,199)):
            for row in (18,19):
                for col in range(left,right):layers['solid'][row][col] = None
        for col,row,width in ((17,14,8),(48,15,9),(85,14,11),(128,15,10),(168,14,11)):
            platform(col,row,width)
        for col in (12,34,71,113,150):obj('bounce_pad',col,18,16,4)
        for col in (45,96,140,180):obj('enemy',col,10,kind='eraser_drone')
        for left,right in ((13,33),(45,69),(82,111),(125,148),(162,188)):
            obj('fragile_section',left,12,(right-left)*16,128)
        checkpoints = (48,88,130,169)
        for index,(col,row) in enumerate(((21,13),(90,13),(173,13))):obj('pickup',col,row,12,12,kind='fragment',pickup_id=index)
        obj('exit',194,15,32,48,target='crash')
    for col in checkpoints:obj('checkpoint',col,17)
    return Tilemap(cols,20,layers,objects)
