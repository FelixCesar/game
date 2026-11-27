"""Clip: contacto, penetración de la mano, retirada y prueba jugable en el castillo."""
from niveles._02_castillo import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from general.ui.pov_arms import PovArms
from general.fx.digital_corruption import draw_signal_patch


class ClipDiscoveryScene(NotepadCinematicScene):
    BACKGROUND='art/cinematicas/castillo_detalle_muro_v1.png'
    ENTRY_FLAG='clip_discovery'
    ENTRY_DURATION = cfg.CLIP_DESCUBRIMIENTO_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.CLIP_DESCUBRIMIENTO_ESCENA_ENTRADA_SENALES
    SOURCES=(BACKGROUND,*PovArms.SOURCES,'art/escritorio/cursor_fuente_v1.png')
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))
    STONE=pygame.Rect(220,98,155,82)

    def __init__(self,game,level):
        super().__init__(game,level)
        self.hand_cache={}

    @staticmethod
    def _ease(value):
        value=max(0,min(1,value));return value*value*(3-2*value)

    def _pose(self):
        time=self.time
        reach=self._ease((time-1.7)/2.1)
        inside=self._ease((time-4.15)/1.0)*(1-self._ease((time-6.0)/1.0))
        withdraw=self._ease((time-6.0)/1.3)
        if self.game.reduce_effects:
            reach=float(reach>=.5);inside=float(inside>=.5);withdraw=float(withdraw>=.5)
        x=110+118*reach-98*withdraw+12*inside
        y=150-37*reach+30*withdraw-16*inside
        return (x,y),inside

    def _hand(self,surface,background):
        size=surface.get_size();scale=size[0]/480
        if size not in self.hand_cache:
            if len(self.hand_cache)>=2:self.hand_cache.clear()
            image=self.hands.arms[0]
            height=round(size[1]*.75)
            self.hand_cache[size]=pygame.transform.scale(image,(round(image.get_width()*height/image.get_height()),height))
        image=self.hand_cache[size]
        position,inside=self._pose()
        previous=surface.get_clip()
        surface.set_clip(previous.clip((0,0,size[0],round(235*scale))))
        surface.blit(image,(round(position[0]*scale),round(position[1]*scale)))
        stone=pygame.Rect(*(round(v*scale) for v in self.STONE))
        if inside:
            # El muro tapa solo la parte que entra; el antebrazo permanece unido fuera del plano.
            step=max(1,round(4*scale))
            for index,x in enumerate(range(stone.left,stone.right,step)):
                depth=stone.h if inside>=1 else max(0,min(stone.h,round(stone.h*inside)+(index%3-1)*round(3*scale)))
                cover=pygame.Rect(x,stone.top,min(step,stone.right-x),depth)
                surface.blit(background,cover,cover)
        surface.set_clip(previous)
        return stone,inside

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        time=self.time;scale=surface.get_width()/480
        if time<1.7:
            surface.blit(frozen,(0,0))
            line='Pix: Esa pared... acaba de parpadear.'
        elif time<9.8:
            surface.blit(background,(0,0))
            stone,inside=self._hand(surface,background)
            if 4.15<=time<7:
                # El aviso queda localizado en la piedra, sin cubrir toda la imagen.
                rect=pygame.Rect(stone.centerx-round(24*scale),stone.top+round(26*scale),round(48*scale),round(30*scale))
                draw_signal_patch(surface,rect,27,0 if self.game.reduce_effects else int(time*12),alpha=110)
            line=('Pix: Debería ser sólida.' if time<4.15 else
                  'Pix: No... no estoy tocando la piedra.' if time<6 else
                  'Pix: El juego... ¿me está obedeciendo?' if time<8 else
                  'Pix: Si puedo atravesarla, puedo seguir.')
        else:
            surface.blit(frozen,(0,0))
            panel=pygame.Rect(round(116*scale),round(34*scale),round(248*scale),round(83*scale))
            surface.fill('#101D33',panel)
            pygame.draw.rect(surface,'#62E8E7',panel,max(1,round(2*scale)))
            self._label(surface,'ERROR DESCUBIERTO: CLIP',(240,56),19,'#62E8E7')
            self._label(surface,'C / Y: atraviesa paredes corruptas',(240,85),13)
            self._label(surface,'La barra cian limita el uso del error',(240,105),11,'#B2CAD6')
            line='Prueba Clip para cruzar el muro. Tú decides cuándo.'
        width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(30*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,round(35*scale)))
        self._label(surface,line,(240,249),12)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
