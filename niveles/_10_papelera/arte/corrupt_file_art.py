"""Poses del Archivo Corrupto con apoyo en botas y escala corporal constante."""
import pygame
from general.fx.digital_corruption import draw_signal_patch


class CorruptFileArt:
    SOURCES=('art/recycle/archivo_corrupto_fuente_v1.png',)
    RECTS=((0,0,443,443),(443,0,444,443),(887,0,401,443),(1288,0,486,443),
           (0,443,443,444),(443,443,444,444),(887,443,443,444),(1330,443,444,444))

    def __init__(self,assets):
        source=assets.image(self.SOURCES[0])
        if source.get_size()!=(1774,887) or not source.get_masks()[3]:raise ValueError('Atlas del Archivo Corrupto incompatible')
        self.frames=[];self.feet=[];self.cache={}
        for rect in self.RECTS:
            cell=source.subsurface(rect);bounds=cell.get_bounding_rect(min_alpha=200)
            if not bounds.w:raise ValueError('Pose vacía del Archivo Corrupto')
            frame=cell.subsurface(bounds);self.frames.append(frame)
            band=frame.subsurface((0,max(0,frame.get_height()-12),frame.get_width(),min(12,frame.get_height())))
            boots=pygame.mask.from_surface(band,200).get_bounding_rects()
            if not boots:raise ValueError('Falta apoyo de botas')
            self.feet.append(((min(r.left for r in boots)+max(r.right for r in boots))/2,frame.get_height()))
        self.reference=self.frames[1].get_height()

    @staticmethod
    def pose(boss,reduced):
        if not boss.active:return 0
        if not boss.alive or boss.state=='stagger':return 5
        if boss.state in ('warn','reload'):return 2
        if boss.state=='attack':return 3
        if boss.state=='recover':return 4
        if boss.moving and not reduced:return (6,1,7,1)[int(boss.walk_time*8)%4]
        return 1

    def draw(self,surface,boss,offset,scale,reduced=False,alpha=255):
        index=self.pose(boss,reduced);frame=self.frames[index];factor=52*scale/self.reference
        size=(max(1,round(frame.get_width()*factor)),max(1,round(frame.get_height()*factor)))
        flip=boss.facing>0;key=(index,size,flip)
        if key not in self.cache:
            image=pygame.transform.scale(frame,size)
            self.cache[key]=pygame.transform.flip(image,True,False) if flip else image
        image=self.cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        px,py=self.feet[index]
        if flip:px=frame.get_width()-px
        pos=((boss.rect.centerx-offset[0])*scale-px*factor,(boss.rect.bottom-offset[1])*scale-py*factor)
        if boss.blocker():
            rect=boss.shell_rect.move(-offset[0],-offset[1]);dest=pygame.Rect(*(round(v*scale) for v in rect))
            for x in (dest.left,dest.right-max(1,round(3*scale))):
                patch=pygame.Rect(x,dest.top,max(1,round(3*scale)),dest.h)
                draw_signal_patch(surface,patch,73,0 if reduced else int(boss.state_age*8)%3,105)
        surface.blit(image,(round(pos[0]),round(pos[1])))
        if boss.alive and boss.state=='recover':
            core=boss.core_rect.move(-offset[0],-offset[1])
            pygame.draw.circle(surface,'#87E7C7',(round(core.centerx*scale),round(core.centery*scale)),max(1,round(12*scale)),max(1,round(scale)))
