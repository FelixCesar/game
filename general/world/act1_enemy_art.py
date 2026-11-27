"""Poses originales de los nuevos enemigos; atlas conservado sin reducir su fuente."""
import math
import pygame
from general.entities.character_art import draw_character
from niveles._03_mazmorra.enemigos.seal_warden import SealWarden


def enemy_motion(warden, state, time, reduced=False):
    """Desplazamiento visual y compresión; nunca altera la zona de daño."""
    if reduced:
        return 0, 0, 1, 1
    if state in ('patrol', 'hover'):
        return math.sin(time*3)*.6, -1-math.sin(time*5)*.8, 1, 1
    if state == 'warn':
        p = min(1, time/.85)
        return -2*p, p, 1+.04*p, 1-.04*p
    if state in ('strike', 'dive'):
        p = min(1, time/(.35 if warden else .4))
        reach = math.sin(p*math.pi)
        return (3 if warden else 0)*reach, -reach, 1-.04*reach, 1+.08*reach
    if state == 'rest':
        p = max(0, 1-time/.55)
        return -p, 0, 1+.1*p, 1-.12*p
    return 0, 0, 1, 1


class Act1EnemyArt:
    def __init__(self,assets):
        source = assets.image('art/enemigos/act1_nuevos_v1.png')
        width,height = source.get_size()
        if min(width,height)<256 or not source.get_masks()[3]:raise ValueError('Atlas de enemigos incompatible')
        self.rows = []
        # La fuente tiene poses de anchura desigual; se aíslan siluetas, no celdas que corten cadenas.
        anchors = ((207,614,991,1550),(214,664,1060,1516))
        for row in range(2):
            band = source.subsurface((0,round(row*height/2),width,round((row+1)*height/2)-round(row*height/2)))
            parts = pygame.mask.from_surface(band,127).connected_components(100)
            parts = sorted(sorted(parts,key=lambda mask:mask.count(),reverse=True)[:4],key=lambda mask:mask.get_bounding_rects()[0].centerx)
            if len(parts)!=4:raise ValueError('Cuatro siluetas por enemigo requeridas')
            reference = max(mask.get_bounding_rects()[0].h for mask in parts)
            frames = []
            for index,mask in enumerate(parts):
                box = mask.get_bounding_rects()[0]
                alpha = pygame.Surface(band.get_size(),pygame.SRCALPHA)
                mask.to_surface(alpha,setcolor=(255,255,255,255),unsetcolor=(0,0,0,0))
                image = band.copy()
                image.blit(alpha,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
                frames.append((image.subsurface(box),round(anchors[row][index]*width/1774)-box.x,reference))
            self.rows.append(tuple(frames))

    def pose(self,surface,row,index,feet,height,facing=1):
        return draw_character(surface,self.rows[row][index],feet,height,facing)

    def draw(self,surface,enemy,offset,scale,reduced):
        warden = isinstance(enemy,SealWarden)
        states = {'patrol':0,'warn':1,'strike':2,'rest':3} if warden else {'hover':0,'warn':1,'dive':2,'rest':3}
        dx,dy,sx,sy = enemy_motion(warden,enemy.state,enemy.clock,reduced)
        hit = enemy.flash.remaining/max(.001,enemy.flash.duration)
        if hit and not reduced:
            dx -= 2*hit
            sx *= 1+.08*hit
            sy *= 1-.08*hit
        feet = ((enemy.rect.centerx-offset[0]+dx*enemy.facing)*scale,
                (enemy.rect.bottom-offset[1]+dy)*scale)
        height = (enemy.rect.h+3)*scale
        shadow = pygame.Rect(0,0,round(enemy.rect.w*scale),max(2,round(2*scale)))
        shadow.midtop = (round((enemy.rect.centerx-offset[0])*scale),round((enemy.rect.bottom-offset[1]+2)*scale))
        pygame.draw.ellipse(surface,'#182337',shadow)
        frame,pivot,reference = self.rows[0 if warden else 1][3 if enemy.flash.active else states[enemy.state]]
        # Transformación pequeña de la fuente entera: las articulaciones conservan su dibujo.
        image = pygame.transform.scale(frame,(max(1,round(frame.get_width()*sx)),max(1,round(frame.get_height()*sy))))
        draw_character(surface,(image,round(pivot*sx),reference),feet,height,enemy.facing)
        if hit:
            center = (round(feet[0]),round(feet[1]-height*.5))
            radius = (3+(1-hit)*5)*scale
            color = '#FFE0A3' if warden else '#99E9DE'
            pygame.draw.line(surface,color,(center[0]-radius,center[1]),(center[0]+radius,center[1]),max(1,round(scale)))
            if not reduced:
                pygame.draw.line(surface,color,(center[0],center[1]-radius),(center[0],center[1]+radius),max(1,round(scale)))
        if not warden and enemy.state in ('hover','warn') and not reduced:
            for side in (-1,1):
                x = feet[0]+side*6*scale
                length = (2+math.sin(enemy.clock*24+side))*scale
                pygame.draw.line(surface,'#81C9CA',(x-length,feet[1]-height*.65),(x+length,feet[1]-height*.65),max(1,round(scale)))
        if enemy.state in ('warn','strike','dive'):
            target = enemy.target.move(-offset[0],-offset[1])
            rect = pygame.Rect(*(round(v*scale) for v in target))
            color = '#FFD58C' if enemy.state=='warn' else '#EF7B9F'
            pygame.draw.rect(surface,color,rect,max(1,round(scale)))
            if warden:
                start = pygame.Vector2(feet[0],feet[1]-height*.5)
                progress = min(1,enemy.clock/.12) if enemy.state=='strike' else .2
                end = start.lerp(pygame.Vector2(rect.center),progress)
                distance = start.distance_to(end)
                points = []
                n = max(2,min(40,round(distance/max(1,4*scale))))
                for i in range(n+1):
                    t = i/n
                    point = start.lerp(end,t)
                    point.y += math.sin(t*math.pi)*(2 if reduced else 4)*scale
                    points.append(point)
                for i,point in enumerate(points):
                    pygame.draw.circle(surface,'#D4AE62' if i%2 else '#796446',point,max(1,round(scale)))
            elif enemy.state=='dive' and not reduced:
                for i in range(1,4):
                    y = feet[1]-height-i*3*scale
                    pygame.draw.line(surface,'#63BABA',(feet[0]-scale,y),(feet[0]+scale,y),max(1,round(scale)))
        if enemy.state=='rest' and enemy.clock<.3 and not reduced:
            spread = (2+enemy.clock*24)*scale
            for side in (-1,1):
                pygame.draw.circle(surface,'#D4AE62' if warden else '#81C9CA',
                                   (round(feet[0]+side*spread),round(feet[1]-2*scale)),max(1,round(scale)))

    def draw_defeat(self,surface,enemy,progress,offset,scale,reduced):
        """Vestigio sin colisión: el espectro se disipa y la máquina se desarma."""
        p = max(0,min(1,progress))
        if p>=1:return
        warden = isinstance(enemy,SealWarden)
        source,pivot,reference = self.rows[0 if warden else 1][3]
        ratio = (enemy.rect.h+3)*scale/reference
        image = pygame.transform.scale(source,(max(1,round(source.get_width()*ratio)),max(1,round(source.get_height()*ratio))))
        pivot = round(pivot*ratio)
        if enemy.facing<0:
            image = pygame.transform.flip(image,True,False)
            pivot = image.get_width()-pivot
        x = round((enemy.rect.centerx-offset[0])*scale)-pivot
        y = round((enemy.rect.bottom-offset[1])*scale)-image.get_height()
        image.set_alpha(round(255*(1-p)))
        if reduced:
            surface.blit(image,(x,y))
            return
        if warden:
            for i in range(8):
                top,bottom = round(i*image.get_height()/8),round((i+1)*image.get_height()/8)
                if bottom<=top:continue
                strip = image.subsurface((0,top,image.get_width(),bottom-top))
                drift = round(math.sin(i*1.7+p*5)*p*5*scale)
                surface.blit(strip,(x+drift,y+top-round(p*(4+i)*scale)))
            for i in range(6):
                size = max(1,round(scale*(1-p)))
                px = x+image.get_width()/2+math.sin(i*2.1)*p*12*scale
                py = y+image.get_height()*(i+1)/7-p*15*scale
                surface.fill('#7ABAB9' if i%2 else '#887298',(round(px),round(py),size,size))
        else:
            for i in range(4):
                col,row = i%2,i//2
                left,right = round(col*image.get_width()/2),round((col+1)*image.get_width()/2)
                top,bottom = round(row*image.get_height()/2),round((row+1)*image.get_height()/2)
                if right<=left or bottom<=top:continue
                piece = image.subsurface((left,top,right-left,bottom-top))
                piece = pygame.transform.rotate(piece,(1 if col else -1)*p*65)
                center = (x+(left+right)/2+(1 if col else -1)*p*10*scale,
                          y+(top+bottom)/2+(-12*p+22*p*p+row*p*3)*scale)
                surface.blit(piece,piece.get_rect(center=center))
