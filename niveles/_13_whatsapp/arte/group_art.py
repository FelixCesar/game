"""Poses grandes del grupo y retratos liberados compartidos por montaje y batalla."""
import pygame


class GroupArt:
    SOURCE='art/whatsapp/grupo_v1.png'

    def __init__(self,assets):
        source=assets.image(self.SOURCE);w,h=source.get_size()
        self.frames=[];self.cache={}
        for index in range(9):
            col,row=index%3,index//3;x,y=round(col*w/3),round(row*h/3)
            cell=source.subsurface((x,y,round((col+1)*w/3)-x,round((row+1)*h/3)-y))
            bounds=cell.get_bounding_rect(min_alpha=180)
            if not bounds.w:raise ValueError('Pose vacía del Grupo Familiar')
            self.frames.append(cell.subsurface(bounds))

    def pose(self,surface,index,feet,height,alpha=255):
        key=(index,round(height))
        if key not in self.cache:
            if len(self.cache)>64:self.cache.clear()
            source=self.frames[index]
            self.cache[key]=pygame.transform.scale(source,(max(1,round(source.get_width()*height/source.get_height())),max(1,round(height))))
        image=self.cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        surface.blit(image,image.get_rect(midbottom=(round(feet[0]),round(feet[1]))))

    def draw(self,surface,boss,offset,scale):
        index={'warn':2,'attack':3,'rest':1,'exposed':4,'dead':5}[boss.state]
        self.pose(surface,index,((boss.rect.centerx-offset[0])*scale,
                  (boss.rect.bottom-offset[1])*scale),64*scale)
