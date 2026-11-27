"""Detalles de reproducción y permisos para los dos últimos recorridos de campaña."""
import pygame
from general.world.checkpoint_art import draw_exit_sign


class LateCampaignArt:
    PERMISSIONS=('LECTURA','ESCRITURA','REINICIO')

    def __init__(self,assets):
        self.assets=assets

    def label(self,surface,text,pos,scale,color):
        font=self.assets.font(None,max(10,round(8*scale)))
        surface.blit(font.render(text,False,color),pos)

    @staticmethod
    def lock(surface,center,scale,revoked):
        x,y=center
        color='#88DBBD' if revoked else '#D5ADC7'
        body=pygame.Rect(round(x-5*scale),round(y),round(10*scale),round(7*scale))
        pygame.draw.rect(surface,color,body)
        shackle=pygame.Rect(round(x-4*scale-(3*scale if revoked else 0)),round(y-7*scale),round(8*scale),round(12*scale))
        pygame.draw.arc(surface,color,shackle,0,3.15,max(1,round(2*scale)))
        pygame.draw.line(surface,'#263144',(x,y+2*scale),(x,y+5*scale),max(1,round(scale)))

    def draw_node(self,surface,dest,index,level,scale):
        done=index<level.stage
        video=level.level_id=='youtube'
        width,height=(128,48) if video else (98,40)
        card=pygame.Rect(0,0,round(width*scale),round(height*scale));card.midbottom=(dest.centerx,round(dest.top-4*scale))
        pygame.draw.line(surface,'#7992A3',card.midbottom,dest.midbottom,max(1,round(scale)))
        pygame.draw.circle(surface,'#88DBBD' if done else '#D5ADC7',dest.midbottom,max(1,round(2*scale)))
        pygame.draw.rect(surface,'#0D1427',card.move(0,2*scale))
        pygame.draw.rect(surface,'#24243A' if video else '#27283C',card)
        pygame.draw.rect(surface,'#7992A3' if video else '#8B647E',card,max(1,round(scale)))
        if video:
            selected=level.active_tab==index%3
            title=f'Pestaña {index%3+1}'
            pygame.draw.rect(surface,'#70384E',(card.x,card.y,card.w,round(11*scale)))
            self.label(surface,title,(card.x+5*scale,card.y+2*scale),scale,'#FFE0D2')
            center=(card.x+14*scale,card.y+24*scale)
            pygame.draw.polygon(surface,'#F39AA7' if not done else '#8CE9BC',
                                [(center[0]-3*scale,center[1]-5*scale),(center[0]+4*scale,center[1]),(center[0]-3*scale,center[1]+5*scale)])
            progress=1 if done else 0
            if done:status='Completado'
            elif index!=level.stage:status='Pendiente'
            elif not selected:status='Q/E: cambia de pestaña'
            elif index==1:
                elapsed=0 if level.ad_started is None else max(0,level.time-level.ad_started)
                progress=min(1,elapsed/level.AD_TIME)
                status=f'Anuncio: {max(0,level.AD_TIME-elapsed):.1f}s' if progress<1 else 'W: omitir anuncio'
            else:status='W: continuar'
            self.label(surface,status,(card.x+26*scale,card.y+21*scale),scale,'#B9DBD8' if done or selected else '#E8C09B')
            bar=pygame.Rect(card.x+5*scale,card.bottom-8*scale,card.w-10*scale,max(1,round(2*scale)))
            pygame.draw.rect(surface,'#4B4C62',bar)
            pygame.draw.rect(surface,'#8CE9BC' if done else '#D4647B',(bar.x,bar.y,round(bar.w*progress),bar.h))
        else:
            self.label(surface,self.PERMISSIONS[index],(card.x+6*scale,card.y+4*scale),scale,'#D9B9CC')
            self.lock(surface,(card.x+14*scale,card.y+23*scale),scale,done)
            text='Revocado' if done else 'W: revocar' if index==level.stage else 'Permiso activo'
            self.label(surface,text,(card.x+27*scale,card.y+21*scale),scale,'#88DBBD' if done else '#EEE0D4')

    def draw_checkpoint(self,surface,dest,checkpoint,level,scale):
        video=level.level_id=='youtube'
        x,y=dest.centerx,dest.bottom
        rect=pygame.Rect(round(x-10*scale),round(y-20*scale),round(20*scale),round(20*scale))
        color='#88DBBD' if checkpoint.active else '#D18CA6' if video else '#A18BAA'
        if video:
            pygame.draw.rect(surface,'#27283C',rect)
            pygame.draw.rect(surface,color,rect,max(1,round(scale)))
            pygame.draw.line(surface,color,(rect.left+3*scale,rect.bottom-4*scale),(rect.right-3*scale,rect.bottom-4*scale),max(1,round(scale)))
            pygame.draw.polygon(surface,color,[(x-3*scale,y-15*scale),(x+4*scale,y-11*scale),(x-3*scale,y-7*scale)])
        else:
            points=[rect.topleft,rect.topright,(rect.right,rect.centery),(rect.centerx,rect.bottom),(rect.left,rect.centery)]
            pygame.draw.polygon(surface,'#27283C',points)
            pygame.draw.polygon(surface,color,points,max(1,round(scale)))
            if checkpoint.active:
                pygame.draw.lines(surface,color,False,[(x-4*scale,y-11*scale),(x-scale,y-8*scale),(x+5*scale,y-15*scale)],max(1,round(scale)))
            else:self.lock(surface,(x,y-11*scale),scale*.6,False)
        if checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            draw_exit_sign(surface,dest,self.assets,scale,'Reaparición activa' if checkpoint.active else 'Punto de reaparición',checkpoint.active)

    def draw_recovery(self,surface,boss,offset,scale):
        if not boss.active or boss.state!='recover':return
        rect=boss.rect.move(-offset[0],-offset[1])
        x,y=rect.centerx*scale,(rect.top-13)*scale
        font=self.assets.font(None,max(10,round(8*scale)))
        label=font.render('Vulnerable: espada',False,'#88DBBD')
        left=max(3,min(surface.get_width()-label.get_width()-3,x-label.get_width()/2))
        plate=label.get_rect(topleft=(round(left),round(y))).inflate(4*scale,2*scale)
        pygame.draw.rect(surface,'#172E38',plate);surface.blit(label,label.get_rect(center=plate.center))
        progress=max(0,min(1,1-boss.clock/boss.RECOVER_TIME))
        pygame.draw.rect(surface,'#88DBBD',(plate.x,plate.bottom,round(plate.w*progress),max(1,round(2*scale))))
