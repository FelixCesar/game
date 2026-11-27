"""Archivos atraídos, impacto y descubrimiento del núcleo desde la mirada de Pix."""
from niveles._10_papelera import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._10_papelera.arte.corrupt_file_art import CorruptFileArt


class RecycleBossIntroScene(NotepadCinematicScene):
    BACKGROUND='art/recycle/fondo_v1.png'
    ENTRY_FLAG='recycle_boss_intro'
    ENTRY_DURATION = cfg.PAPELERA_JEFE_INTRODUCCION_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.PAPELERA_JEFE_INTRODUCCION_ESCENA_ENTRADA_SENALES
    SOURCES=(BACKGROUND,*NotepadCinematicScene.SOURCES[1:],*CorruptFileArt.SOURCES)
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))

    def __init__(self,game,level,boss):
        super().__init__(game,level)
        self.boss=boss;self.art=CorruptFileArt(game.assets);self.actor_cache={}

    def _finish(self):
        if self.finished:return
        self.finished=True
        for flag in (self.flag,'recycle_boss_hint'):
            if flag not in self.game.save['flags']:self.game.save['flags'].append(flag)
        save.write(self.game.save)
        self.boss.activate();self.boss.facing=-1
        self.game.scenes.pop();self.game.audio.play_music('recycle_boss.wav')

    def _actor(self,surface,index,anchor,height,alpha=255):
        scale=surface.get_width()/480;frame=self.art.frames[index]
        factor=height*scale/self.art.reference
        size=tuple(max(1,round(v*factor)) for v in frame.get_size())
        key=(index,size)
        if key not in self.actor_cache:self.actor_cache[key]=pygame.transform.scale(frame,size)
        px,py=self.art.feet[index]
        image=self.actor_cache[key]
        if alpha<255:image=image.copy();image.set_alpha(alpha)
        surface.blit(image,(round(anchor[0]*scale-px*factor),round(anchor[1]*scale-py*factor)))

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        t=self.time;scale=surface.get_width()/480;reduced=self.game.reduce_effects
        surface.blit(background,(0,0))
        if t<8.1:
            floor=210 if t<3.5 else 222
            surface.fill('#263B57',(0,round(floor*scale),surface.get_width(),round(15*scale)))
            pygame.draw.line(surface,'#80A9B8',(0,round(floor*scale)),(surface.get_width(),round(floor*scale)),max(1,round(scale)))
        if t<3.5:
            # La caída termina en el mismo apoyo que sostiene las poses siguientes.
            fall=max(0,min(1,(t-1.4)/1.2))
            if reduced:fall=float(t>=2.6)
            self._actor(surface,0 if t<2.6 else 1,(270,210-230*(1-fall*fall)),100)
            for i in range(12):
                p=max(0,min(1,(t-.3)/1.4));x=(30+i*37)*(1-p)+270*p
                y=(190-(i%3)*35)*(1-p)+100*p
                if p<1:pygame.draw.rect(surface,'#E8D9B8',(round(x*scale),round(y*scale),round(12*scale),round(7*scale)))
            line='Pix: Los archivos… se están moviendo.'
        elif t<8.1:
            index=2 if t<6.2 else 3
            self._actor(surface,index,(240,222),155)
            guard=max(0,min(1,(t-5.5)/.7))
            self.hands.draw(surface,guard,t,reduced,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
            if t>=6.2:
                flight=min(1,(t-6.2)/1.2)
                if reduced:flight=float(flight>=.5)
                for i in range(3):
                    x=240+(i-1)*170*flight;y=130+70*flight
                    w=8+22*flight;h=5+12*flight
                    rect=pygame.Rect(round(x*scale),round(y*scale),round(w*scale),round(h*scale))
                    surface.fill('#E8D9B8',rect);pygame.draw.line(surface,'#607EA5',rect.midleft,rect.midright,max(1,round(scale)))
            line='Archivo Corrupto: Nadie recupera lo que fue borrado.'
        elif t<9.8:
            self._actor(surface,4,(205,235),190)
            self._cursor(surface,1,pointing=True)
            line='Cursor: ¡El núcleo! Usa Clip, restaura y retírate.'
        else:
            surface.blit(frozen,(0,0));line='Pix: Todavía podemos salvarte.'
        width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
