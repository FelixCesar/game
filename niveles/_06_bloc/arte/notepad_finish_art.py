"""Fuentes nativas de puerta y Supresor, con apoyos revisados por pose."""
import pygame


class NotepadFinishArt:
    SOURCES=('art/notepad/puerta_fuente_v1.png','art/notepad/supresor_combate_v2.png','art/notepad/supresor_caminar_v2.png')
    def __init__(self,assets):
        self.doors=self._frames(assets.image(self.SOURCES[0]),2,1)
        self.boss=self._frames(assets.image(self.SOURCES[1]),4,3)
        self.walk=self._frames(assets.image(self.SOURCES[2]),4,2)
        self.feet=((154,239),(165,240),(175,243),(173,248),(157,246),(189,240),(209,231),(213,231),(163,244),(170,247),(177,246),(182,243))
        self.walk_feet=((180,309),(178,309),(177,307),(176,307),(178,310),(176,309),(176,307),(174,306))
        self.cache={}

    @staticmethod
    def _frames(source,cols,rows):
        w,h=source.get_size();frames=[]
        if not source.get_masks()[3]:raise ValueError('Falta transparencia en el arte del Bloc')
        for row in range(rows):
            for col in range(cols):
                rect=pygame.Rect(round(col*w/cols),round(row*h/rows),round((col+1)*w/cols)-round(col*w/cols),round((row+1)*h/rows)-round(row*h/rows))
                cell=source.subsurface(rect);bounds=cell.get_bounding_rect(min_alpha=200)
                if not bounds.w:raise ValueError('Pose vacia en el arte del Bloc')
                frames.append(cell.subsurface(bounds))
        return frames

    def draw_door(self,surface,rect,opened,keys,scale):
        frame=self.doors[int(opened)];height=round(rect.h*scale)
        size=(max(1,round(rect.w*scale)),height)
        key=('door',opened,size)
        if key not in self.cache:self.cache[key]=pygame.transform.scale(frame,size)
        dest=self.cache[key].get_rect(midbottom=(round(rect.centerx*scale),round(rect.bottom*scale)))
        surface.blit(self.cache[key],dest)
        for index,letter in enumerate(keys):
            if letter.lit:
                center=(round(dest.left+dest.w*(.21+index*.096)),round(dest.top+dest.h*.15))
                pygame.draw.circle(surface,'#5CE8BF',center,max(1,round(scale)))

    @staticmethod
    def boss_pose(boss,reduced=False):
        state=boss.state;age=boss.state_age
        if state=='hurt' or boss.flash.active:return 'combat',10 if age<.16 else 11
        if state=='warn':return 'combat',3 if reduced else min(3,1+int(age/.85*3))
        if state=='attack':return 'combat',6 if reduced else min(7,4+int(age/.36*4))
        if state=='recover':return 'combat',9 if reduced or age>.2 else 8
        if state=='arrival':return 'combat',3
        if state=='land':return 'combat',9 if age<.25 else 11
        if state=='turn':return 'combat',11
        if boss.moving and not reduced:
            return 'walk',(int(boss.walk_time*10)*(-1 if boss.walking_back else 1))%8
        return 'combat',0

    def draw_boss(self,surface,boss,offset,scale,reduced=False):
        if not boss.armed:return
        if boss.state=='arrival':
            progress=max(0,min(1,(boss.rect.y+96)/(boss.landing_y+96)))
            ground=((boss.rect.centerx-offset[0])*scale,(boss.landing_y+boss.rect.h-offset[1])*scale)
            shadow=pygame.Rect(0,0,max(4,round((12+16*progress)*scale)),max(2,round(3*scale)))
            shadow.midbottom=(round(ground[0]),round(ground[1]))
            pygame.draw.ellipse(surface,'#B9A2C6',shadow)
        family,index=self.boss_pose(boss,reduced)
        frames=self.walk if family=='walk' else self.boss
        anchors=self.walk_feet if family=='walk' else self.feet
        frame=frames[index]
        # Ambas hojas usan la misma altura de ojos y apoyos propios, sin igualar el alto del arma.
        factor=27*scale/(228.7 if family=='walk' else 167.9)
        size=(max(1,round(frame.get_width()*factor)),max(1,round(frame.get_height()*factor)))
        flip=boss.facing>0;key=('boss',family,index,size,flip)
        if key not in self.cache:
            image=pygame.transform.scale(frame,size)
            self.cache[key]=pygame.transform.flip(image,True,False) if flip else image
        px,py=anchors[index]
        if flip:px=frame.get_width()-px
        position=((boss.rect.centerx-offset[0])*scale-px*factor,(boss.rect.bottom-offset[1])*scale-py*factor)
        surface.blit(self.cache[key],(round(position[0]),round(position[1])))
