"""Última señal de Chrome: derrota, página restaurada y regreso al escritorio."""
from niveles._07_chrome import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._07_chrome.cinematicas.offline_entry_scene import OfflineEntryScene
from niveles._07_chrome.arte.offline_art import OfflineArt


class OfflineEndingScene(NotepadCinematicScene):
    BACKGROUND=OfflineEntryScene.BACKGROUND
    EXIT_FLAG='offline_reconnection'
    EXIT_DURATION = cfg.SIN_CONEXION_CIERRE_ESCENA_SALIDA_DURACION
    EXIT_CUES = cfg.SIN_CONEXION_CIERRE_ESCENA_SALIDA_SENALES
    SOURCES=(*OfflineEntryScene.SOURCES,OfflineArt.SOURCES[1])
    SOUNDS=tuple(dict.fromkeys(name for _,name in EXIT_CUES))

    def __init__(self,game,level,boss):
        super().__init__(game,level,exiting=True)
        self.boss_rect=boss.rect.move(-level.camera.offset[0],-level.camera.offset[1])
        self.facing=boss.facing
        self.frames=OfflineArt._split(game.assets.image(OfflineArt.SOURCES[1]))
        self.reference=max(frame.get_height() for frame in self.frames)
        self.actor_cache={};self.desktop_frame=pygame.Surface(game.presentation.get_size())
        self.desktop.draw_presentation(self.desktop_frame)
        frame=self.frames[7]
        self.pieces=[]
        for y in range(0,frame.get_height(),32):
            for x in range(0,frame.get_width(),32):
                rect=pygame.Rect(x,y,min(32,frame.get_width()-x),min(32,frame.get_height()-y))
                if frame.subsurface(rect).get_bounding_rect(min_alpha=200).w:
                    self.pieces.append(rect)

    def _dino(self,surface,close=False,breakup=0):
        scale=surface.get_width()/480
        frame=self.frames[7]
        height=128 if close else self.boss_rect.h
        factor=height*scale/self.reference
        anchor=pygame.Vector2(326,218) if close else pygame.Vector2(self.boss_rect.midbottom)
        anchor*=scale
        if self.game.reduce_effects:breakup=float(breakup>=.5)
        if breakup>=1:return
        entries=self.pieces if breakup else (frame.get_rect(),)
        for number,rect in enumerate(entries):
            delay=(number*7%13)*.018 if breakup else 0
            loose=max(0,min(1,(breakup-delay)/(1-delay)))
            key=(surface.get_size(),close,number,bool(breakup),self.facing)
            if key not in self.actor_cache:
                image=pygame.transform.scale(frame.subsurface(rect),
                    (max(1,round(rect.w*factor)),max(1,round(rect.h*factor))))
                if self.facing>0:image=pygame.transform.flip(image,True,False)
                self.actor_cache[key]=image
            image=self.actor_cache[key]
            x=frame.get_width()-rect.right if self.facing>0 else rect.x
            position=anchor+pygame.Vector2(x-frame.get_width()/2,rect.y-frame.get_height())*factor
            position+=pygame.Vector2(((number*17%19)-9)*loose*3,-180*loose*loose)*scale
            if loose:
                image=image.copy();image.set_alpha(round(255*(1-loose)))
            surface.blit(image,(round(position.x),round(position.y)))

    def _page(self,surface):
        scale=surface.get_width()/480
        surface.fill('#F1F2F3')
        surface.fill('#D8DDE3',(0,18*scale,surface.get_width(),25*scale))
        self._label(surface,'Chrome / Conexión restablecida',(190,30),14,'#344B63')
        # Las tres antenas se convierten en una única ruta de señal.
        progress=max(0,min(1,(self.time-4.8)/1.3))
        if self.game.reduce_effects:progress=float(progress>=.5)
        pygame.draw.line(surface,'#BDC9CD',(round(130*scale),round(101*scale)),
                         (round(350*scale),round(101*scale)),max(1,round(2*scale)))
        pygame.draw.line(surface,'#287C74',(round(130*scale),round(101*scale)),
                         (round((130+220*progress)*scale),round(101*scale)),max(1,round(3*scale)))
        for index in range(3):
            color='#287C74' if progress>=(index+1)/3 else '#BDC9CD'
            pygame.draw.circle(surface,color,(round((130+index*110)*scale),round(101*scale)),max(1,round(6*scale)))
        self._label(surface,'Conexión restablecida',(240,139),21,'#287C74')
        self._label(surface,'La página vuelve a responder.',(240,162),12,'#535B64')
        button=pygame.Rect(round(145*scale),round(181*scale),round(190*scale),round(29*scale))
        surface.fill('#287C74' if self.time<7.3 else '#1C5E59',button)
        self._label(surface,'Volver al escritorio',(240,195),14)

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        width,height=surface.get_size();scale=width/480;time=self.time
        reduced=self.game.reduce_effects
        if time<1.6:
            surface.blit(frozen,(0,0));self._dino(surface)
            line='Pix: Las tres señales... están conectadas.'
        elif time<4.8:
            surface.blit(background,(0,0))
            self._dino(surface,True,max(0,min(1,(time-2.7)/1.8)))
            self.hands.draw(surface,.6,time,reduced,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(2,-2))
            line='Dinosaurio: ¿Ya no tengo que correr solo?'
        elif time<7.6:
            self._page(surface)
            image=self._layers(surface.get_size())[2][3]
            progress=max(0,min(1,(time-5.7)/1.2))
            if reduced:progress=float(progress>=.5)
            progress=progress*progress*(3-2*progress)
            target=pygame.Vector2(330*scale-image.get_width()*.95,195*scale-image.get_height()*.6)
            start=pygame.Vector2(width*1.05,height*.4)
            position=start.lerp(target,progress)
            if 7.3<=time<7.45:position.y+=2*scale
            surface.blit(image,(round(position.x),round(position.y)))
            line='Pix: Lo conseguimos. La salida está ahí.'
        else:
            desktop=self.desktop_frame
            if desktop.get_size()!=surface.get_size():desktop=pygame.transform.scale(desktop,surface.get_size())
            surface.blit(desktop,(0,0))
            progress=max(0,min(1,(time-7.6)/1.3))
            if reduced:progress=float(progress>=.5)
            if progress<1:
                page=surface.copy();self._page(page)
                for index in range(12):
                    left=round(index*width/12);right=round((index+1)*width/12)
                    p=max(0,min(1,(progress-index*.018)/.8))
                    shift=round(height*p)
                    surface.blit(page,(left,-shift),pygame.Rect(left,0,right-left,height))
            line='Cursor: Gracias. Ya casi está.' if time<9.8 else 'Pix: ¿Ya casi... qué?'
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,round(35*scale)))
        self._label(surface,line,(240,249),14)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
