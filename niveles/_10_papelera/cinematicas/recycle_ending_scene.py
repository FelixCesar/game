"""Restauración del Archivo y cruce subjetivo de la puerta de Papelera."""
from niveles._10_papelera import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene
from niveles._10_papelera.arte.corrupt_file_art import CorruptFileArt
from niveles._10_papelera.arte.recycle_art import RecycleArt


class RecycleEndingScene(RecycleBossIntroScene):
    SAVE_FLAG='recycle_defeat'
    EXIT_FLAG='recycle_exit'
    SAVE_DURATION = cfg.PAPELERA_CIERRE_ESCENA_GUARDADO_DURACION
    EXIT_DURATION = cfg.PAPELERA_CIERRE_ESCENA_SALIDA_DURACION
    SAVE_CUES = cfg.PAPELERA_CIERRE_ESCENA_GUARDADO_SENALES
    EXIT_CUES = cfg.PAPELERA_CIERRE_ESCENA_SALIDA_SENALES
    SOURCES=(*RecycleBossIntroScene.SOURCES,*RecycleArt.SOURCES)
    SOUNDS=tuple(dict.fromkeys(name for _,name in SAVE_CUES+EXIT_CUES))

    def __init__(self,game,level,*,exiting=False):
        NotepadCinematicScene.__init__(self,game,level,saved=not exiting,exiting=exiting)
        self.art=CorruptFileArt(game.assets);self.actor_cache={};self.pieces=[];self.piece_cache={}
        frame=self.art.frames[5]
        for y in range(0,frame.get_height(),24):
            for x in range(0,frame.get_width(),24):
                rect=pygame.Rect(x,y,min(24,frame.get_width()-x),min(24,frame.get_height()-y))
                image=frame.subsurface(rect)
                if image.get_bounding_rect(min_alpha=200).w:self.pieces.append((image,rect))
        self.terrain=level.recycle_art if level.recycle_art else RecycleArt(game.assets,game.save['character'])
        self.desktop_frame=None
        if exiting:
            self.desktop_frame=pygame.Surface(game.presentation.get_size())
            self.desktop.draw_presentation(self.desktop_frame)

    def _finish(self):
        if self.finished:return
        self.level.file_release=None
        NotepadCinematicScene._finish(self)

    def on_enter(self):
        super().on_enter()
        if not self.exiting:self.game.audio.play_music('recycle_restored.wav',loop=False)

    def on_exit(self):
        if self.game.audio.current_music=='recycle_restored.wav':self.game.audio.stop_music()
        super().on_exit()

    def _restore(self,surface,progress):
        scale=surface.get_width()/480;factor=140*scale/self.art.reference
        if self.game.reduce_effects:progress=float(progress>=.5)
        px,py=self.art.feet[5]
        for number,(image,rect) in enumerate(self.pieces):
            delay=(number%5)*.035;p=max(0,min(1,(progress-delay)/(1-delay)))
            key=(number,surface.get_size())
            if key not in self.piece_cache:
                self.piece_cache[key]=pygame.transform.scale(image,(max(1,round(rect.w*factor)),max(1,round(rect.h*factor))))
            tile=self.piece_cache[key]
            origin=pygame.Vector2(240*scale+(rect.x-px)*factor,225*scale+(rect.y-py)*factor)
            target=pygame.Vector2((95+number%3*145)*scale,180*scale)
            position=origin.lerp(target,p)
            if p:
                tile=tile.copy();tile.set_alpha(round(255*(1-p)))
            surface.blit(tile,(round(position.x),round(position.y)))

    def _defeat(self,surface,background,frozen):
        t=self.time;scale=surface.get_width()/480
        surface.blit(background,(0,0))
        surface.fill('#263B57',(0,round(225*scale),surface.get_width(),round(10*scale)))
        if t<1.6:
            self._actor(surface,4,(240,225),140)
            self.hands.draw(surface,.4,t,self.game.reduce_effects,bottom=.87,roots=((.025,1.13),(.98,1.13)),angles=(2,-2))
            return 'Pix: No voy a borrarte.'
        if t<5.7:
            progress=max(0,min(1,(t-1.6)/2.6));self._restore(surface,progress)
            if t>=3:
                for i in range(3):
                    self.terrain._sprite(surface,5,pygame.Rect(68+i*145,150,54,68),(0,0),scale)
            return 'Archivo: Mis fragmentos… vuelven a encajar.'
        if t<7.5:
            for i in range(3):
                self.terrain._sprite(surface,5,pygame.Rect(68+i*145,150,54,68),(0,0),scale)
            self._cursor(surface,1,pointing=True)
            return 'Cursor: Restaurados. La puerta ya responde.'
        surface.blit(frozen,(0,0))
        return 'Pix: Vámonos. Aquí ya no queda nadie atrapado.'

    def _door(self,surface,scale):
        self.terrain._sprite(surface,7,pygame.Rect(143,35,194,200),(0,0),scale)

    def _aperture(self,surface,desktop,progress,scale):
        left=187*(1-progress);top=69-51*progress
        for row in range(8):
            y=top+(235-top)*row/8;bottom=top+(235-top)*(row+1)/8
            inset=max(0,3-row)*5*(1-progress)
            opening=pygame.Rect(round((left+inset)*scale),round(y*scale),
                                round((480-2*left-2*inset)*scale),round(bottom*scale)-round(y*scale))
            surface.blit(desktop,opening,opening)
            if progress<1:
                for x in (opening.left,opening.right):
                    pygame.draw.line(surface,'#B99B6C',(x,opening.top),(x,opening.bottom),max(1,round(2*scale)))

    def _leave(self,surface,background):
        t=self.time;scale=surface.get_width()/480;size=surface.get_size()
        desktop=self.desktop_frame
        if desktop.get_size()!=size:desktop=pygame.transform.scale(desktop,size)
        if t>=4.8:
            surface.blit(desktop,(0,0))
            return 'Cursor: Aquí, Pix. De vuelta en el escritorio.' if t<5.8 else 'Pix: Sigamos.'
        surface.blit(background,(0,0))
        self._door(surface,scale)
        progress=max(0,min(1,(t-1.7)/2.5))
        if self.game.reduce_effects:progress=float(progress>=.5)
        # El escritorio aparece detrás del umbral; el mundo conserva su escala.
        self._aperture(surface,desktop,progress,scale)
        self.hands.draw(surface,progress,t,self.game.reduce_effects,bottom=.87,
                        roots=((.025,1.13),(.98,1.13)),angles=(2+progress*8,-2-progress*5))
        return 'Pix: Esta vez la salida está abierta.'

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        line=self._leave(surface,background) if self.exiting else self._defeat(surface,background,frozen)
        scale=surface.get_width()/480;width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
