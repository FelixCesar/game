"""Marco del monitor, habitación original y Cursor con su identidad de compañero."""
import pygame
from niveles._14_youtube.arte.video_art import VideoArt
from niveles._05_escritorio.arte.cursor_art import CursorArt
from niveles._15_umbral.arte.cursor_virus_art import CursorVirusArt
from general.entities.character_art import character_frame,draw_character


class ThresholdArt:
    ROOM='art/cinematicas/umbral_habitacion_pov_v1.png'
    SOURCES=(*VideoArt.SOURCES,'art/escritorio/cursor_fuente_v1.png',ROOM,CursorVirusArt.SOURCE)

    def __init__(self,assets,character):
        self.video=VideoArt(assets,character)
        self.exit_room=assets.image(self.ROOM)
        self.frames=tuple(frame.subsurface(frame.get_bounding_rect(min_alpha=200)) for frame in CursorArt(assets).frames)
        self.cache={}
        self.virus=CursorVirusArt(assets)

    def cursor_pose(self,surface,index,center,height,angle=0,alpha=255):
        key=(index,round(height),round(angle))
        if key not in self.cache:
            source=self.frames[index];image=pygame.transform.scale(source,(max(1,round(source.get_width()*height/source.get_height())),max(1,round(height))))
            self.cache[key]=pygame.transform.rotate(image,round(angle)) if angle else image
        image=self.cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        dest=image.get_rect(center=(round(center[0]),round(center[1])));surface.blit(image,dest)
        return dest

    def room(self,surface):
        key=('room',surface.get_size())
        if key not in self.cache:
            image=pygame.transform.scale(self.exit_room,surface.get_size())
            image.fill((148,163,184),special_flags=pygame.BLEND_RGB_MULT);self.cache[key]=image
        surface.blit(self.cache[key],(0,0))

    def draw(self,surface,level):
        scale=surface.get_width()/480;self.room(surface)
        def project(rect):return pygame.Rect(*(round(v*scale) for v in rect))
        color=('#E2B873','#8EE6E2','#EB8CB4')[level.cursor.phase-1]
        portal=project(pygame.Rect(12,34,456,199))
        pygame.draw.rect(surface,'#0B1426',portal,max(1,round(4*scale)))
        pygame.draw.rect(surface,color,portal,max(1,round(scale)))
        # Los cables de la interfaz convergen en el destino que Cursor intenta ocupar.
        if level.cursor.active:
            center=project(level.cursor.rect).center
            pygame.draw.lines(surface,color,False,(center,(center[0],portal.bottom),portal.midbottom),max(1,round(scale)))
            target=project(level.cursor.target)
            if level.cursor.state in ('warn','attack'):
                pygame.draw.rect(surface,'#FF627E' if level.cursor.state=='attack' else color,target,max(1,round(2*scale)))
                if level.cursor.state=='attack':
                    for y in range(target.top,target.bottom,max(1,round(8*scale))):
                        pygame.draw.line(surface,color,(target.left,y),(target.right,y),max(1,round(scale)))
        self.video.platform(surface,pygame.Rect(16,208,448,26),project,scale)
        player=level.player
        frame=character_frame(self.video.animations,player,level.game.reduce_effects,level.death_timer)
        if not player.dead or int(level.time*8)%2==0:
            draw_character(surface,frame,(player.rect.centerx*scale,player.rect.bottom*scale),24*scale,player.facing)
        boss=level.cursor
        if boss.active:
            index={'warn':4,'attack':5,'recover':6}[boss.state]
            if boss.state=='warn' and boss.clock<.5:
                index=2 if level.game.reduce_effects else (2,3)[int(level.time*5)%2]
            self.virus.draw(surface,index,(boss.rect.centerx*scale,boss.rect.centery*scale),68*scale,
                            facing=1 if player.rect.centerx>boss.rect.centerx else -1)
            if boss.state=='recover':
                core=project(pygame.Rect(boss.rect.centerx-7,boss.rect.centery-7,14,14))
                pygame.draw.rect(surface,'#FFE3A2',core,max(1,round(scale)))
        elif level.word_done and level.defeat_time<1:
            p=level.defeat_time
            self.virus.draw(surface,7,(boss.rect.centerx*scale,(boss.rect.centery+10*p)*scale),
                            max(1,(68-20*p)*scale),alpha=round(255*(1-p)))
        if sword:=player.sword_rect():
            from niveles._01_pradera.arte.pradera_art import PraderaArt
            PraderaArt._draw_sword_arc(surface,project(sword),player.facing,scale)
        text=self.video.text
        surface.fill('#080E1B',project(pygame.Rect(0,0,480,32)))
        text(surface,'EL UMBRAL / VIRUS CURSOR',(10*scale,5*scale),scale,color,11)
        text(surface,f'Vida {player.hp} · Cursor {max(0,boss.hp) if not level.word_done else 0}/9',(310*scale,7*scale),scale,size=10)
        name=('CLIC: sal del objetivo','ARRASTRE: salta sobre la selección','SELECCIÓN: busca un borde libre')[boss.phase-1]
        text(surface,'Cursor contenido' if level.word_done else name,(10*scale,21*scale),scale,size=8)
        surface.fill('#080E1B',project(pygame.Rect(0,240,480,30)))
        hint=('W: continuar' if level.word_done else 'Flechas / A-D: moverse · Espacio: saltar · X/J: espada · Esc: pausa')
        text(surface,hint,(8*scale,248*scale),scale,size=9)
        if boss.active and boss.state=='recover':text(surface,'¡GOLPEA EL NÚCLEO EXPUESTO!',(123*scale,229*scale),scale,'#8EE6E2',10)
