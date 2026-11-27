"""Bocadillos y mensajes marcados de WhatsApp, sin lógica de lectura o combate."""
import pygame
from general.world.checkpoint_art import draw_exit_sign


class ChatDetails:
    MESSAGES = ('¿Sigues ahí, Pix?', 'Ese Cursor no es de aquí.',
                'Escucha antes de reenviar.', 'No le des tus permisos.')

    def __init__(self,assets):
        self.assets=assets

    @staticmethod
    def ticks(surface,x,y,scale):
        for shift in (0,4):
            pygame.draw.lines(surface,'#78DDF4',False,[(x+(shift-3)*scale,y),
                              (x+(shift-1)*scale,y+2*scale),(x+(shift+3)*scale,y-3*scale)],max(1,round(scale)))

    def draw_message(self,surface,dest,index,level,scale):
        done=index<level.stage
        current=index==level.stage
        card=pygame.Rect(0,0,round(132*scale),round(46*scale));card.midbottom=(dest.centerx,round(dest.top-4*scale))
        pygame.draw.line(surface,'#6F9892',card.midbottom,dest.midbottom,max(1,round(scale)))
        pygame.draw.rect(surface,'#081E26',card.move(0,2*scale),border_radius=max(1,round(3*scale)))
        pygame.draw.rect(surface,'#194E42' if done else '#143B3B',card,border_radius=max(1,round(3*scale)))
        pygame.draw.polygon(surface,'#194E42' if done else '#143B3B',
                            [card.bottomleft,(card.left+8*scale,card.bottom),(card.left,card.bottom+5*scale)])
        font=self.assets.font(None,max(10,round(8*scale)))
        header=font.render('Verificado' if done else 'Mensaje original' if current else 'Pendiente',False,'#78DDF4' if done else '#9EC7BB')
        surface.blit(header,(card.left+6*scale,card.top+5*scale))
        text=font.render(self.MESSAGES[index],False,'#E0F0E3')
        surface.blit(text,(card.left+6*scale,card.top+17*scale))
        if done:
            self.ticks(surface,card.right-16*scale,card.bottom-8*scale,scale)
        elif current:
            text=font.render('Mantén W para leer',False,'#A3C7BD')
            surface.blit(text,(card.left+6*scale,card.bottom-13*scale))
            progress=max(0,min(1,level.read_progress/level.READ_TIME))
            bar=pygame.Rect(card.left+6*scale,card.bottom-4*scale,card.w-12*scale,max(1,round(2*scale)))
            pygame.draw.rect(surface,'#34585A',bar)
            pygame.draw.rect(surface,'#78DDF4',(bar.x,bar.y,round(bar.w*progress),bar.h))

    def draw_checkpoint(self,surface,dest,checkpoint,level,scale):
        rect=pygame.Rect(0,0,round(18*scale),round(16*scale));rect.midbottom=dest.midbottom
        pygame.draw.rect(surface,'#143B3B',rect,border_radius=max(1,round(3*scale)))
        color='#87E7C7' if checkpoint.active else '#6F9892'
        pygame.draw.rect(surface,color,rect,max(1,round(scale)),border_radius=max(1,round(3*scale)))
        pygame.draw.polygon(surface,color,[rect.bottomleft,(rect.left+5*scale,rect.bottom),(rect.left,rect.bottom+3*scale)])
        if checkpoint.active:self.ticks(surface,rect.centerx-2*scale,rect.centery+scale,scale)
        else:
            for row in (5,9):pygame.draw.line(surface,color,(rect.left+4*scale,rect.top+row*scale),(rect.right-4*scale,rect.top+row*scale),max(1,round(scale)))
        if checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            draw_exit_sign(surface,dest,self.assets,scale,'Reaparición activa' if checkpoint.active else 'Punto de reaparición',checkpoint.active)
