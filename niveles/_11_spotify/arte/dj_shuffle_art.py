"""Seis poses originales con escala constante y ancla de apoyo en las botas."""
import pygame


class DJShuffleArt:
    SOURCES=('art/spotify/dj_shuffle_fuente_v1.png',)

    def __init__(self,assets):
        source=assets.image(self.SOURCES[0]);self.frames=[];self.feet=[];self.cache={}
        if source.get_size()!=(1536,1024) or not source.get_masks()[3]:raise ValueError('Atlas de DJ Shuffle incompatible')
        for row in range(2):
            for col in range(3):
                cell=source.subsurface((col*512,row*512,512,512));bounds=cell.get_bounding_rect(min_alpha=200)
                if not bounds.w:raise ValueError('Pose vacía de DJ Shuffle')
                frame=cell.subsurface(bounds);self.frames.append(frame)
                band=frame.subsurface((0,frame.get_height()-10,frame.get_width(),10))
                boots=pygame.mask.from_surface(band,200).get_bounding_rects()
                self.feet.append(((min(r.left for r in boots)+max(r.right for r in boots))/2,frame.get_height()))
        self.reference=self.frames[0].get_height()

    def draw(self,surface,boss,offset,scale):
        index=5 if boss.state=='stagger' or not boss.alive else 4 if boss.pause_open else 3 if boss.state=='attack' else (1,2,0,0)[boss.pattern] if boss.state=='warn' else 0
        frame=self.frames[index];factor=72*scale/self.reference
        size=(max(1,round(frame.get_width()*factor)),max(1,round(frame.get_height()*factor)));key=(index,size)
        if key not in self.cache:self.cache[key]=pygame.transform.scale(frame,size)
        px,py=self.feet[index]
        surface.blit(self.cache[key],(round((boss.rect.centerx-offset[0])*scale-px*factor),round((boss.rect.bottom-offset[1])*scale-py*factor)))
