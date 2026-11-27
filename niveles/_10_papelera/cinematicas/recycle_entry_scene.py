"""Entrada subjetiva desde el icono real hasta la primera estación de Papelera."""
from niveles._10_papelera import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._10_papelera.arte.recycle_art import RecycleArt


class RecycleEntryScene(NotepadCinematicScene):
    BACKGROUND='art/recycle/fondo_v1.png'
    ENTRY_FLAG='recycle_entry'
    ENTRY_DURATION = cfg.PAPELERA_ENTRADA_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.PAPELERA_ENTRADA_ESCENA_ENTRADA_SENALES
    SOURCES=(BACKGROUND,*NotepadCinematicScene.SOURCES[1:],*RecycleArt.SOURCES)
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))

    def __init__(self,game,level,origin,icon_rect):
        super().__init__(game,level)
        self.origin=origin.copy();self.icon_rect=icon_rect.copy()
        self.terrain=level.recycle_art if level.recycle_art else RecycleArt(game.assets,game.save['character'])

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        scale=surface.get_width()/480;t=self.time;reduced=self.game.reduce_effects
        surface.blit(background,(0,0))
        if t<2.2:
            origin=self.origin
            if origin.get_size()!=surface.get_size():origin=pygame.transform.scale(origin,surface.get_size())
            surface.blit(origin,(0,0))
            rect=self.icon_rect.inflate(8,8)
            box=pygame.Rect(*(round(v*scale) for v in rect))
            pygame.draw.rect(surface,'#87E7C7',box,max(1,round(2*scale)))
            if t>=1.5:
                progress=min(1,(t-1.5)/.7)
                if reduced:progress=float(progress>=.5)
                # La apertura parte del icono; las piezas revelan el destino sin encoger el escritorio.
                for y in range(18,235,16):
                    for x in range(0,480,16):
                        distance=pygame.Vector2(x,y).distance_to(rect.center)/550
                        if progress<distance:continue
                        tile=pygame.Rect(round(x*scale),round(y*scale),round(16*scale),round(16*scale))
                        surface.blit(background,tile,tile)
            line='Cursor: Sígueme. Por aquí.'
        elif t<4.7:
            descent=(t-2.2)/2.5
            if reduced:descent=0
            for i in range(4):
                y=(i*92-descent*260)%368-70
                x=-80 if i%2 else 350
                self.terrain._sprite(surface,2,pygame.Rect(x,round(y),210,68),(0,0),scale)
            self.hands.draw(surface,.8,t,reduced,bottom=.87,roots=((.025,1.13),(.98,1.13)),angles=(6,-4))
            line='Pix: ¿Todo esto fue descartado?'
        elif t<7.6:
            for x in range(0,480,128):
                self.terrain._sprite(surface,0,pygame.Rect(x,224,128,48),(0,0),scale)
            self.terrain._sprite(surface,4,pygame.Rect(211,119,66,105),(0,0),scale)
            self._cursor(surface,1,pointing=True)
            if t<5.7:
                self.hands.draw(surface,.4,t,reduced,bottom=.87,roots=((.025,1.13),(.98,1.13)),angles=(2,-2))
            line='Cursor: Todavía hay tres archivos recuperables.'
        else:
            surface.blit(frozen,(0,0))
            line='Mantén W / Arriba junto a cada archivo para restaurarlo.'
        width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
