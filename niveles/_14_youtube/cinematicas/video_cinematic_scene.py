"""Recuerdos, señal sin ventana y devolución de la imagen al monitor."""
from niveles._14_youtube import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene


class VideoCinematicScene(NotepadCinematicScene):
    BACKGROUND='art/cinematicas/habitacion_fuente_v1.png'
    SOURCES=(BACKGROUND,*NotepadCinematicScene.SOURCES[1:])
    DURATIONS = cfg.VIDEO_CINEMATICA_ESCENA_DURACIONES
    CUES = cfg.VIDEO_CINEMATICA_ESCENA_SENALES
    SOUNDS=tuple(name for _,name in CUES)

    def __init__(self,game,level,mode):
        super().__init__(game,level)
        self.mode=mode;self.flag='video_v3_movie_'+mode
        self.duration=self.DURATIONS[mode];self.cues=self.CUES

    def _finish(self):
        if self.finished:return
        self.finished=True
        flags=self.game.save['flags']
        if self.flag not in flags:flags.append(self.flag)
        if self.mode=='defeat':
            for flag in ('video_v3_boss_defeated','youtube_done',self.level.ROUTE_FLAG):
                if flag not in flags:flags.append(flag)
            self.level.in_video_arena=False
            self.level._show_banner('Imagen recuperada. El umbral espera en el escritorio')
        save.write(self.game.save);self.game.scenes.pop()
        if self.mode=='boss':self.level._start_video_boss()
        else:self.level._play_level_music()

    def progress(self,start,length):
        p=max(0,min(1,(self.time-start)/length))
        return float(p>=.5) if self.game.reduce_effects else p*p*(3-2*p)

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        t=self.time;scale=surface.get_width()/480;art=self.level.video_art
        surface.blit(background,(0,0))
        def box(rect):return pygame.Rect(*(round(v*scale) for v in rect))
        def hands(pose=0):
            self.hands.draw(surface,pose,t,self.game.reduce_effects,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)))
        def frame(index,rect):
            dest=box(rect);art.sprite(surface,5,dest)
            inner=pygame.Rect(dest.x+dest.w*.12,dest.y+dest.h*.32,dest.w*.76,dest.h*.46)
            source=art.backgrounds[('archivo','anuncio','directo')[index]]
            key=('movie',index,inner.size)
            if key not in self.scaled:self.scaled[key]=pygame.transform.scale(source,inner.size)
            surface.blit(self.scaled[key],inner)
        if self.mode=='entry':
            if t<2.7:
                p=self.progress(.2,1.8)
                for i in range(3):frame(i,(-130+i*150+160*p,67+i*15,140,100))
                hands();line='Pix: Esa habitación… yo estaba ahí.'
            elif t<5.4:
                frame(2,(80,37,320,190));hands(self.progress(2.8,1.2))
                line='Cursor: La imagen está partida entre tres fuentes.'
            else:
                surface.blit(frozen,(0,0));self._cursor(surface,self.progress(5.4,1.4),pointing=True)
                line='Pix: Encontraré el fotograma que falta.'
        elif self.mode=='boss':
            if t<2.7:
                for i in range(3):frame(i,(18+i*150,60+i*14,144,100))
                hands(1);line='Pix: Ya tengo las tres imágenes. Abre la salida.'
            elif t<5.4:
                closed=min(3,1+int((t-2.7)/.85))
                for i in range(closed,3):frame(i,(18+i*150,60+i*14,144,100))
                self._label(surface,'SEÑAL ACTIVA',(240,174),18,'#E3B971')
                hands();line='Pix: Las cerré… pero algo sigue emitiendo.'
            elif t<7.5:
                p=self.progress(5.4,1.4)
                art.enemy_art.pose(surface,1,3, (240*scale,(65+115*p)*scale),110*scale,1)
                hands(1);line='Pestaña Fantasma: Sin mí, no hay otro lado.'
            else:
                surface.blit(frozen,(0,0));self._cursor(surface,1,pointing=True)
                self._label(surface,'Q / E: señal   W: silenciar   X / J: espada',(240,188),12)
                line='Cursor: Busca la señal encendida. Silénciala y golpea.'
        else:
            if t<2.7:
                surface.blit(frozen,(0,0));p=self.progress(.1,2)
                art.enemy_art.pose(surface,1,7,(300*scale,(175+30*p)*scale),
                                    (80-55*p)*scale,1,round(255*(1-p)))
                line='Pix: Ahora sí… silencio.'
            elif t<5.4:
                p=self.progress(2.7,2)
                for i in range(3):frame(i,(30+i*140+(1-i)*140*p,70,140,100))
                hands(1);line='Pix: Es mi mesa. La lámpara sigue encendida.'
            else:
                frame(2,(60,28,360,200));self._cursor(surface,self.progress(5.4,1.2))
                line='Cursor: Conserva esa imagen. Ya tenemos dónde abrir el umbral.'
        surface.fill('#080E1B',box((0,0,480,18)))
        surface.fill('#080E1B',box((0,235,480,35)))
        self._label(surface,line,(240,248),10)
        self._label(surface,'Esc / Start: omitir',(419,264),8,'#9FB7C9')
        return True
