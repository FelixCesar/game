"""Cuatro poses humanas; el cuerpo real solo se materializa fuera del monitor."""
import pygame


class HomecomingActor:
    SOURCE='art/cinematicas/retorno_humano_v1.png'
    BOXES=((95,104,600,276),(1038,87,263,288),(280,501,274,482),(1062,456,180,526))
    REFERENCE=526

    def __init__(self,assets):
        source=assets.image(self.SOURCE)
        self.frames=tuple(source.subsurface(box) for box in self.BOXES);self.cache={}

    def image(self,index,height):
        key=index,round(height)
        if key not in self.cache:
            source=self.frames[index];ratio=height/self.REFERENCE
            self.cache[key]=pygame.transform.scale(source,(max(1,round(source.get_width()*ratio)),max(1,round(source.get_height()*ratio))))
        return self.cache[key]

    def draw(self,surface,index,feet=(172,230),height=210):
        scale=surface.get_width()/480;image=self.image(index,height*scale)
        rect=image.get_rect(midbottom=(round(feet[0]*scale),round(feet[1]*scale)))
        surface.blit(image,rect);return rect

    def cross(self,surface,progress,screen):
        scale=surface.get_width()/480;image=self.image(0,210*scale)
        p=max(0,min(1,progress))
        rect=image.get_rect(topleft=(round((screen.left-10-140*p)*scale),round((screen.bottom+1)*scale)))
        old=surface.get_clip()
        band=max(1,round(4*scale));front=round(image.get_width()*p)
        # El cuerpo se recompone de cabeza a pies, con borde de píxeles escalonado.
        for y in range(0,image.get_height(),band):
            edge=max(0,min(image.get_width(),front+round(((y//band*7)%5-2)*2*scale)))
            surface.set_clip(old.clip(pygame.Rect(rect.x,rect.y+y,edge,min(band,image.get_height()-y))))
            surface.blit(image,rect)
        surface.set_clip(old);return rect
