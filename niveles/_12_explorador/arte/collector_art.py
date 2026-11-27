"""Poses originales y señales del Recolector, a resolución final."""
import pygame
from general.entities.character_art import draw_character


class CollectorArt:
    def __init__(self,assets):
        source=assets.image('art/explorador/recolector_v1.png')
        if source.get_size()!=(1774,887) or not source.get_masks()[3]:
            raise ValueError('Fuente del Recolector incompatible')
        self.frames=[]
        w,h=source.get_size()
        for row in range(2):
            for col in range(4):
                cell=source.subsurface((round(col*w/4),round(row*h/2),round((col+1)*w/4)-round(col*w/4),round((row+1)*h/2)-round(row*h/2)))
                bounds=cell.get_bounding_rect(min_alpha=150)
                if not bounds.w:raise ValueError('Pose vacía del Recolector')
                self.frames.append((cell.subsurface(bounds),round(cell.get_width()*.51)-bounds.x,360))

    def pose(self,enemy,reduced):
        if enemy.flash.active:return 6
        if enemy.state=='scan' or enemy.state=='warn':return 3
        if enemy.state=='attack':return 5
        if enemy.state=='recover':return 6 if enemy.clock<.18 else 0
        if reduced:return 0 if enemy.state=='patrol' else 4
        return (1,4,2,4)[int(enemy.walk_time*9)%4] if enemy.state=='chase' else (1,0,2,0)[int(enemy.walk_time*7)%4]

    def draw(self,surface,enemy,offset,scale,reduced):
        feet=((enemy.rect.centerx-offset[0])*scale,(enemy.rect.bottom-offset[1])*scale)
        draw_character(surface,self.frames[self.pose(enemy,reduced)],feet,25*scale,enemy.facing)
        if enemy.state in ('scan','warn'):
            start=(feet[0]+enemy.facing*5*scale,feet[1]-13*scale)
            length=(32 if enemy.state=='scan' else 18)*scale*enemy.facing
            color='#CCB26D' if enemy.state=='scan' else '#F0A982'
            for dy in (-6,6):
                pygame.draw.line(surface,color,start,(start[0]+length,start[1]+dy*scale),max(1,round(scale)))
        if enemy.state=='warn':
            pygame.draw.circle(surface,'#F0C780',(round(feet[0]),round(feet[1]-29*scale)),max(1,round(2*scale)))
        area=enemy.attack_rect()
        if area:
            box=pygame.Rect(*(round(v*scale) for v in area.move(-offset[0],-offset[1])))
            pygame.draw.arc(surface,'#F0A982',box,-1.3,1.3,max(1,round(scale)))

    def draw_defeat(self,surface,rect,remaining,facing,offset,scale,reduced):
        if remaining<=0:return
        frame,pivot,reference=self.frames[7]
        ratio=25*scale/reference
        image=pygame.transform.scale(frame,(max(1,round(frame.get_width()*ratio)),max(1,round(frame.get_height()*ratio))))
        if facing<0:image=pygame.transform.flip(image,True,False);pivot=frame.get_width()-pivot
        image.set_alpha(round(255*min(1,remaining/.55)))
        x=round((rect.centerx-offset[0])*scale-pivot*ratio)
        y=round((rect.bottom-offset[1])*scale-image.get_height())
        surface.blit(image,(x,y))
