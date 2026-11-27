"""Poses del Reenvío y la Nota de Voz con base común, sin reducir fuentes."""
from niveles._13_whatsapp import config as cfg
import pygame
from niveles._13_whatsapp.enemigos.forwarder import Forwarder


class ChatEnemyArt:
    SOURCES=('art/whatsapp/reenvio_v1.png','art/whatsapp/nota_voz_v1.png')
    HEIGHTS = cfg.CHAT_ENEMIGO_ARTE_ALTURAS

    def __init__(self,assets):
        self.frames=[];self.cache={}
        for path in self.SOURCES:
            source=assets.image(path);w,h=source.get_size();poses=[]
            for index in range(8):
                col,row=index%4,index//4
                x,y=round(col*w/4),round(row*h/2)
                cell=source.subsurface((x,y,round((col+1)*w/4)-x,round((row+1)*h/2)-y))
                bounds=cell.get_bounding_rect(min_alpha=180)
                if not bounds.w:raise ValueError('Pose del chat vacía')
                poses.append((cell.subsurface(bounds),cell.get_width()/2-bounds.x,
                              cell.get_height()*.85))
            self.frames.append(poses)

    def pose(self,surface,kind,index,feet,height,facing=1,alpha=255):
        key=(kind,index,round(height),facing)
        if key not in self.cache:
            if len(self.cache)>96:self.cache.clear()
            source,pivot,reference=self.frames[kind][index]
            ratio=height/reference
            image=pygame.transform.scale(source,(max(1,round(source.get_width()*ratio)),
                                                 max(1,round(source.get_height()*ratio))))
            native=1 if kind==0 else -1
            if facing!=native:
                image=pygame.transform.flip(image,True,False)
                pivot=source.get_width()-pivot
            self.cache[key]=(image,round(pivot*ratio))
        image,pivot=self.cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        surface.blit(image,(round(feet[0]-pivot),round(feet[1]-image.get_height())))

    def draw(self,surface,enemy,offset,scale,reduced):
        kind=0 if isinstance(enemy,Forwarder) else 1
        if enemy.flash.active:index=6
        elif kind==0:
            index={'idle':0 if reduced else (1,0,2,0)[int(enemy.walk_time*8)%4],
                   'warn':3,'split':4,'dash':5,'recover':0}[enemy.state]
        else:
            index={'warn':3,'wave':4,'rest':5}[enemy.wave.state]
            if not reduced and enemy.wave.state=='rest' and .6<enemy.wave.clock<1.2:
                index=1+int(enemy.wave.clock*8)%2
        height=self.HEIGHTS[kind]*(.8 if kind==0 and enemy.is_copy else 1)*scale
        self.pose(surface,kind,index,((enemy.rect.centerx-offset[0])*scale,
                  (enemy.rect.bottom-offset[1])*scale),height,enemy.facing)
