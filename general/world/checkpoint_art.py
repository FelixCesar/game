"""Señal compartida de reaparición, independiente del escenario."""
import math
import pygame


def draw_exit_sign(surface,dest,assets,scale,text,opened):
    """Indica el destino sin cambiar la zona real de transición."""
    if not surface.get_rect().colliderect(dest.inflate(round(32*scale),round(32*scale))):
        return
    font = assets.font(None,max(10,round(8*scale)))
    label = font.render(text,False,'#B4E4D4' if opened else '#C3ADC5')
    x = max(4,min(surface.get_width()-label.get_width()-4,dest.centerx-label.get_width()/2))
    y = max(32*scale,dest.top-15*scale)
    box = pygame.Rect(round(x-3*scale),round(y-2*scale),label.get_width()+round(6*scale),label.get_height()+round(4*scale))
    pygame.draw.rect(surface,'#25293B',box)
    pygame.draw.line(surface,'#93BCAA' if opened else '#655B76',box.bottomleft,box.bottomright,max(1,round(scale)))
    surface.blit(label,(x,y))


def draw_checkpoint(surface,dest,checkpoint,level,scale):
    active = checkpoint.active
    color = '#8FE2DE' if active else '#B8A6CA'
    x,y = dest.centerx,dest.bottom
    stroke = max(1,round(scale))
    pygame.draw.rect(surface,'#27283D',(round(x-6*scale),round(y-3*scale),round(12*scale),round(3*scale)))
    pygame.draw.line(surface,'#81798C',(x,y-3*scale),(x,y-25*scale),max(1,round(2*scale)))
    pygame.draw.line(surface,'#C6B8C9',(x,y-3*scale),(x,y-25*scale),stroke)
    wave = 0 if level.game.reduce_effects else math.sin(level.time*3+checkpoint.rect.x)*scale
    flag = [(x+scale,y-23*scale),(x+13*scale,y-22*scale+wave),
            (x+10*scale,y-17*scale+wave),(x+scale,y-17*scale)]
    pygame.draw.polygon(surface,'#32626B' if active else '#514763',flag)
    pygame.draw.lines(surface,color,False,flag,stroke)
    pygame.draw.circle(surface,color,(round(x),round(y-26*scale)),max(1,round(2*scale)))
    if active:
        pygame.draw.lines(surface,color,False,[(x+3*scale,y-20*scale),(x+5*scale,y-18*scale),(x+8*scale,y-21*scale)],stroke)
    flash = level.checkpoint_flash
    if flash and flash[0]==checkpoint.rect.centerx:
        p = (level.time-flash[1])/.7
        if 0<=p<1 and not level.game.reduce_effects:
            ring = pygame.Rect(0,0,round((12+p*22)*scale),round((4+p*8)*scale))
            ring.center = x,y-2*scale
            pygame.draw.ellipse(surface,color,ring,stroke)
    near = abs(level.player.rect.centerx-checkpoint.rect.centerx)<64
    if near:
        text = 'Reaparición activa' if active else 'Punto de reaparición'
        font = level.game.assets.font(None,max(10,round(9*scale)))
        label = font.render(text,False,color)
        left = max(4,min(surface.get_width()-label.get_width()-4,dest.x-22*scale))
        top = max(30*scale,y-39*scale)
        plate = pygame.Rect(round(left-2*scale),round(top-scale),label.get_width()+round(4*scale),label.get_height()+round(2*scale))
        pygame.draw.rect(surface,'#25293B',plate)
        surface.blit(label,(left,top))
