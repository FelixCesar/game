"""Del icono real a los puentes de la catedral musical, sin anticipar física."""
from niveles._11_spotify import config as cfg
import pygame
from math import cos,pi
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._10_papelera.cinematicas.recycle_entry_scene import RecycleEntryScene
from niveles._11_spotify.arte.spotify_art import SpotifyArt


class SpotifyEntryScene(RecycleEntryScene):
    BACKGROUND='art/spotify/fondo_v1.png'
    ENTRY_FLAG='spotify_entry'
    ENTRY_DURATION = cfg.SPOTIFY_ENTRADA_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.SPOTIFY_ENTRADA_ESCENA_ENTRADA_SENALES
    SOURCES=(*SpotifyArt.SOURCES,*NotepadCinematicScene.SOURCES[1:])
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))

    def __init__(self,game,level,origin,icon_rect):
        NotepadCinematicScene.__init__(self,game,level)
        self.origin=origin.copy();self.icon_rect=icon_rect.copy();self.terrain=level.spotify_art
        if self.terrain:self.terrain.draw(self.frozen,level,show_ui=False)

    def draw_presentation(self,surface):
        if self.time<2.2:return RecycleEntryScene.draw_presentation(self,surface)
        background,frozen,_=self._layers(surface.get_size());scale=surface.get_width()/480;t=self.time
        surface.blit(background,(0,0))
        if t<4.7:
            phase=(t-2.2)/self.level.BEAT
            for i in range(3):
                y=190-i*26-12*(1-cos(phase*pi/2))/2
                if self.game.reduce_effects:y=190-i*26
                if self.terrain:self.terrain.sprite(surface,0,pygame.Rect(35+i*145,round(y),120,40),(0,0),scale)
            self.hands.draw(surface,.6,t,self.game.reduce_effects,bottom=.87,roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
            line='Pix: Hasta el suelo sigue la música.'
        elif t<7.6:
            if self.terrain:
                for x in range(0,480,128):self.terrain.sprite(surface,0,pygame.Rect(x,205,128,54),(0,0),scale)
                self.terrain.sprite(surface,1,pygame.Rect(213,184,54,40),(0,0),scale)
            beat=(t-4.7)/self.level.BEAT
            on_beat=abs(beat-round(beat))*self.level.BEAT<=self.level.WINDOW
            color='#87E7C7' if on_beat else '#E6BA6A'
            pygame.draw.circle(surface,color,(round(240*scale),round(200*scale)),round(8*scale),max(1,round(2*scale)))
            for i in range(4):pygame.draw.circle(surface,color,(round((195+i*30)*scale),round(90*scale)),round(6*scale),0 if on_beat and i==round(beat)%4 else max(1,round(scale)))
            self._cursor(surface,1)
            line='Cursor: Tres pistas. Pulsa cuando el aro esté verde.'
        else:
            surface.blit(frozen,(0,0));line='W / Arriba: pulsa al compás. Mantener no cuenta.'
        width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
