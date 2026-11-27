"""Ocho poses por criatura, conservadas a resolución de fuente."""
from niveles._14_youtube import config as cfg
import pygame
from niveles._14_youtube.enemigos.buffer import Buffer


class VideoEnemyArt:
    SOURCE='art/youtube/enemigos_v1.png'
    HEIGHTS = cfg.VIDEO_ENEMIGO_ARTE_ALTURAS

    def __init__(self,assets):
        source=assets.image(self.SOURCE);w,h=source.get_size()
        self.frames=[[],[]];self.cache={}
        for index in range(16):
            col,row=index%4,index//4;x,y=round(col*w/4),round(row*h/4)
            cell=source.subsurface((x,y,round((col+1)*w/4)-x,round((row+1)*h/4)-y))
            bounds=cell.get_bounding_rect(min_alpha=180)
            if not bounds.w:raise ValueError('Pose de enemigo de vídeo vacía')
            self.frames[index//8].append((cell.subsurface(bounds),cell.get_width()/2-bounds.x,cell.get_height()*.85))

    def pose(self,surface,kind,index,feet,height,facing=1,alpha=255):
        key=(kind,index,round(height),facing)
        if key not in self.cache:
            if len(self.cache)>96:self.cache.clear()
            source,pivot,reference=self.frames[kind][index];ratio=height/reference
            image=pygame.transform.scale(source,(max(1,round(source.get_width()*ratio)),max(1,round(source.get_height()*ratio))))
            if kind==0 and facing<0:
                image=pygame.transform.flip(image,True,False);pivot=source.get_width()-pivot
            self.cache[key]=(image,round(pivot*ratio))
        image,pivot=self.cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        surface.blit(image,(round(feet[0]-pivot),round(feet[1]-image.get_height())))

    def draw(self,surface,enemy,offset,scale,reduced,paused):
        kind=0 if isinstance(enemy,Buffer) else 1
        if enemy.flash.active:index=6
        elif kind==0:
            index={'idle':0 if reduced else (1,0,2,0)[int(enemy.walk_time*8)%4],
                   'warn':3,'attack':4,'recover':5}[enemy.state]
        else:
            index={'hidden':0,'warn':1 if enemy.clock<.3 else 2 if enemy.clock<.65 else 3,
                   'attack':4,'recover':5}[enemy.state]
        feet=((enemy.rect.centerx-offset[0])*scale,(enemy.rect.bottom-offset[1])*scale)
        self.pose(surface,kind,index,feet,self.HEIGHTS[kind]*scale,enemy.facing)
        if (kind==0 and (paused or enemy.state=='warn')) or (kind==1 and enemy.state=='warn'):
            box=pygame.Rect(*(round(v*scale) for v in enemy.rect.inflate(4,4).move(-offset[0],-offset[1])))
            pygame.draw.rect(surface,'#8FF0DD' if kind==0 and paused else '#E7A978',box,max(1,round(scale)))
