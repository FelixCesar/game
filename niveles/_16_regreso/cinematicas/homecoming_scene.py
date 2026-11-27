"""Contener al virus, cruzar el monitor y recuperar la identidad humana."""
from niveles._16_regreso import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._16_regreso.arte.homecoming_actor import HomecomingActor
from general.entities.character_art import draw_character


class HomecomingScene(NotepadCinematicScene):
    BACKGROUND='art/cinematicas/retorno_habitacion_v1.png'
    SOURCES=(BACKGROUND,HomecomingActor.SOURCE,*NotepadCinematicScene.SOURCES[1:])
    ENTRY_FLAG='threshold_v1_home'
    ENTRY_DURATION = cfg.REGRESO_CASA_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.REGRESO_CASA_ESCENA_ENTRADA_SENALES
    SOUNDS=tuple(name for _,name in ENTRY_CUES)
    SCREEN=pygame.Rect(293,79,78,43)

    def __init__(self,game,level):
        super().__init__(game,level)
        self.human=HomecomingActor(game.assets)
        frames,reference=level.threshold_art.video.animations['fall']
        self.knight=(*frames[0],reference)

    def _finish(self):
        if self.finished:return
        self.finished=True
        flags=self.game.save['flags'];endings=self.game.save['endings']
        if self.flag not in flags:flags.append(self.flag)
        if 'home' not in endings:endings.append('home')
        self.game.save['level']='desktop';save.write(self.game.save)
        self.game.scenes.pop();self.level._go('credits')

    def progress(self,start,length):
        p=max(0,min(1,(self.time-start)/length))
        return float(p>=.5) if self.game.reduce_effects else p*p*(3-2*p)

    def draw_presentation(self,surface):
        room,frozen,_=self._layers(surface.get_size())
        scale=surface.get_width()/480;t=self.time;art=self.level.threshold_art
        def box(rect):return pygame.Rect(*(round(v*scale) for v in rect))
        def label(text,pos,size=10,color='#FFF1CC'):self._label(surface,text,pos,size,color)
        if t<3.2:
            art.room(surface);p=self.progress(.1,2.3)
            core=(240*scale,(170+18*p)*scale)
            art.virus.draw(surface,6 if t<.9 else 7,core,(150-50*p)*scale,alpha=round(255*(1-.5*p)))
            for i in range(5):
                x=210+i*14;end=240+(i-2)*35*p
                pygame.draw.line(surface,('#D885BB','#D5F47A')[i%2],
                                 (round(x*scale),round((135+i*7)*scale)),
                                 (round(end*scale),round((196+i*3)*scale)),max(1,round(scale)))
            if t>=2.4:
                pygame.draw.rect(surface,'#8EE6E2',box((164,78,152,128)),max(1,round(2*scale)))
                label('CONTENIDO',(240,92),12,'#8EE6E2')
            line='Pix: Se acabó. No vas a usar mi cuerpo.'
        elif t<6:
            art.room(surface);p=self.progress(3.2,2.1)
            art.video.platform(surface,pygame.Rect(16,208,448,26),box,scale)
            frames,reference=art.video.animations['run']
            index=0 if self.game.reduce_effects else int(t*9)%len(frames)
            draw_character(surface,(*frames[index],reference),((100+140*p)*scale,208*scale),48*scale)
            pygame.draw.rect(surface,'#8EE6E2',box((12,34,456,199)),max(1,round(scale)))
            line='Pix: Esta vez cruzo por mí.'
        elif t<8.5:
            art.room(surface);p=self.progress(6,1.8)
            self.hands.draw(surface,p,t,self.game.reduce_effects,bottom=.87,
                            roots=((.025+.11*p,1.13),(.98,1.13)),angles=(6+7*p,-2))
            line=''
        else:
            surface.blit(room,(0,0));screen=box(self.SCREEN)
            surface.fill('#080E1B',screen)
            if t<11.5:
                p=self.progress(8.5,3)
                old=surface.get_clip();surface.set_clip(old.clip(screen))
                if p<.35:
                    source,pivot,reference=self.knight;source=source.copy()
                    source.set_alpha(round(255*(1-p/.35)))
                    draw_character(surface,(source,pivot,reference),((self.SCREEN.centerx-26*p)*scale,
                                   (self.SCREEN.bottom-3)*scale),30*scale,-1)
                if not self.game.reduce_effects:
                    for i in range(9):
                        x=self.SCREEN.left+int((i*11+t*18)%self.SCREEN.w)
                        surface.fill(('#8EE6E2','#D5F47A','#E8E1EE')[i%3],box((x,90+i%5*5,2,2)))
                surface.set_clip(old);body=self.human.cross(surface,p,self.SCREEN)
                if not self.game.reduce_effects:
                    destination=pygame.Vector2(body.left/scale+body.w/scale*p,body.top/scale+12)
                    origin=pygame.Vector2(self.SCREEN.centerx,self.SCREEN.bottom)
                    for i in range(8):
                        point=origin.lerp(destination,(i/8+t*.3)%1)
                        surface.fill(('#8EE6E2','#E8E1EE','#D5F47A')[i%3],box((point.x,point.y,2,2)))
                line=''
            else:
                # La estrella y los restos quedan dentro de NULL, no en la habitación.
                art.virus.draw(surface,7,(self.SCREEN.centerx*scale,112*scale),30*scale)
                label('NULL',(self.SCREEN.centerx,87),8,'#8EE6E2')
                pygame.draw.ellipse(surface,'#131A24',box((152,228,40,4)))
                pose=1 if t<14 else 2 if t<17 else 3
                self.human.draw(surface,pose)
                line='' if t<14 else 'Pix: Mis manos…' if t<17 else 'Pix: Estoy en casa.'
                if t>=17:
                    surface.fill('#080E1B',screen)
                    label('NULL',(self.SCREEN.centerx,95),10,'#8EE6E2')
                    label('CONTENIDO',(self.SCREEN.centerx,109),7,'#8EE6E2')
        surface.fill('#080E1B',box((0,0,480,18)))
        surface.fill('#080E1B',box((0,235,480,35)))
        if line:label(line,(240,248))
        label('Esc / Start: omitir',(419,264),8,'#9FB7C9')
        return True
