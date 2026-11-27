"""Conversaciones, memoria y coro: cinco montajes con acciones y cortes de plano."""
from niveles._13_whatsapp import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._13_whatsapp.arte.group_art import GroupArt


class ChatCinematicScene(NotepadCinematicScene):
    BACKGROUND='art/whatsapp/fondo_v1.png'
    SOURCES=(BACKGROUND,GroupArt.SOURCE,*NotepadCinematicScene.SOURCES[1:])
    DURATIONS = cfg.CHAT_CINEMATICA_ESCENA_DURACIONES
    CUES = cfg.CHAT_CINEMATICA_ESCENA_SENALES
    SOUNDS=tuple(dict.fromkeys(name for cues in CUES.values() for _,name in cues))

    def __init__(self,game,level,mode):
        super().__init__(game,level)
        self.mode=mode;self.flag='chat_v3_movie_'+mode
        self.duration=self.DURATIONS[mode];self.cues=self.CUES[mode]
        source=self.background;w,h=source.get_size();height=round(w*9/16)
        self.background=source.subsurface((0,h-height if mode=='entry' else 0,w,height))
        self.actor=GroupArt(game.assets)
        if mode=='exit':
            from niveles._05_escritorio.escena import DesktopScene
            self.desktop=DesktopScene(game)

    def _finish(self):
        if self.finished:return
        self.finished=True
        flags=self.game.save['flags']
        if self.flag not in flags:flags.append(self.flag)
        if self.mode=='discovery':
            if self.level.DISCOVERY_FLAG not in flags:flags.append(self.level.DISCOVERY_FLAG)
        elif self.mode=='defeat':
            for flag in (self.level.BOSS_FLAG,self.level.VOICE_FLAG):
                if flag not in flags:flags.append(flag)
            self.level.word_done=True
            self.level._show_banner('Voz original a salvo. La salida del santuario está abierta')
        elif self.mode=='exit':
            for flag in (self.level.ROUTE_FLAG,'whatsapp_done'):
                if flag not in flags:flags.append(flag)
            self.game.save['level']='desktop'
        save.write(self.game.save)
        self.game.scenes.pop()
        if self.mode=='exit':self.game.scenes.replace(self.desktop)
        elif self.mode=='discovery':self.level._begin_group_movie()
        else:
            if self.mode=='boss':self.level._start_group()
            self.level._play_level_music()

    def progress(self,start,duration):
        value=max(0,min(1,(self.time-start)/duration))
        return float(value>=.5) if self.game.reduce_effects else value*value*(3-2*value)

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        surface.blit(background,(0,0))
        scale=surface.get_width()/480;t=self.time
        def prop(index,rect):
            self.level.chat_art.sprite(surface,index,pygame.Rect(*(round(v*scale) for v in rect)))
        def hands(gesture=0):
            self.hands.draw(surface,gesture,t,self.game.reduce_effects,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)))
        if self.mode=='entry':
            if t<2.6:
                p=self.progress(.2,1.5)
                prop(2,(-160+300*p,82,200,86))
                self._label(surface,'Para Pix',(240,124),18,'#193E40')
                line='Pix: Alguien sigue escribiéndome.'
            elif t<5.4:
                p=self.progress(2.6,2)
                for index in range(3):
                    prop(2,(35+index*145,150-index*36-30*p,120,56))
                hands(p)
                line='Cursor: Sigue las respuestas hasta su origen.'
            else:
                self._cursor(surface,self.progress(5.4,1.2),pointing=True)
                line='Pix: Los reenvíos no cuentan toda la historia.'
        elif self.mode=='discovery':
            if t<2.8:
                prop(3,(205,58,70,135));hands(self.progress(.5,1.7))
                line='Pix: Esta nota… no está recortada.'
            elif t<6.2:
                prop(2,(85,67,310,126))
                self._label(surface,'Luz · 23:12',(240,122),17,'#193E40')
                self._label(surface,'«Sigo aquí. No cierres la sesión.»',(240,147),14,'#193E40')
                for i in range(13):
                    height=4+(i*7%15)
                    if not self.game.reduce_effects:height+=round(3*self.progress(2.8+i*.06,.8))
                    pygame.draw.line(surface,'#4D8B66',((181+i*10)*scale,176*scale),((181+i*10)*scale,(176-height)*scale),max(1,round(2*scale)))
                line='Pix: Esa voz… viene de fuera.'
            else:
                self._cursor(surface,1,pointing=t>=8.1)
                line='Cursor: Conozco esa habitación.' if t<8.1 else 'Pix: ¿Cómo? Cursor: Hay… registros. Sigamos.'
        elif self.mode=='boss':
            if t<3:
                p=self.progress(.2,2.5)
                for i in range(3):
                    x=65+i*175+(1-i)*70*p
                    self.actor.pose(surface,6+i,(x*scale,(158+35*p)*scale),65*scale)
                line='Las voces se responden unas a otras… sin escuchar.'
            elif t<5.5:
                self.actor.pose(surface,0,(240*scale,220*scale),160*scale)
                hands(self.progress(3,.9))
                line='Pix: Son fragmentos. Han perdido su contexto.'
            else:
                self.actor.pose(surface,2 if t<7.2 else 1,(290*scale,220*scale),160*scale)
                line='GRUPO FAMILIAR: ¡Cita lo que dije, no lo que reenviaron!'
        elif self.mode=='defeat':
            if t<2.8:
                self.actor.pose(surface,4 if t<1 else 5,(240*scale,222*scale),155*scale)
                line='El ruido se corta. Las voces vuelven a separarse.'
            elif t<5.8:
                p=self.progress(2.8,2.5)
                for i in range(3):
                    self.actor.pose(surface,6+i,((90+i*150)*scale,(190-85*p)*scale),65*scale,round(255*(1-.6*p)))
                hands(self.progress(3.1,1.2))
                line='Luz: Aquí seguimos. Encuentra la ventana.'
            else:
                prop(4,(170,37,140,180))
                self._cursor(surface,1,pointing=True)
                line='Pix: Ya tengo una voz. Ahora necesito ver el otro lado.'
        else:
            if t<2.5:
                prop(4,(155,25,170,205));hands(self.progress(.3,1.7))
                for side in (-1,1):
                    p=self.progress(.2,1.9)
                    prop(5,(240+side*(55+190*p)-55,35,110,190))
                line='Pix: Esta vez, me llevo el mensaje completo.'
            else:
                self.desktop.draw_presentation(surface)
                line='La voz queda contigo. El escritorio espera.'
        width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),13)
        self._label(surface,'Esc / Start: omitir',(420,264),8,'#9FB7C9')
        return True
