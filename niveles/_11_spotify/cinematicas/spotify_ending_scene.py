"""Silencio de DJ Shuffle y cruce subjetivo hasta el escritorio de la partida."""
from niveles._11_spotify import config as cfg
import pygame
from math import sin,pi
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._11_spotify.cinematicas.spotify_boss_intro_scene import SpotifyBossIntroScene
from niveles._10_papelera.cinematicas.recycle_ending_scene import RecycleEndingScene
from niveles._11_spotify.arte.dj_shuffle_art import DJShuffleArt


class SpotifyEndingScene(SpotifyBossIntroScene):
    SAVE_FLAG='spotify_defeat'
    EXIT_FLAG='spotify_exit'
    SAVE_DURATION = cfg.SPOTIFY_CIERRE_ESCENA_GUARDADO_DURACION
    EXIT_DURATION = cfg.SPOTIFY_CIERRE_ESCENA_SALIDA_DURACION
    SAVE_CUES = cfg.SPOTIFY_CIERRE_ESCENA_GUARDADO_SENALES
    EXIT_CUES = cfg.SPOTIFY_CIERRE_ESCENA_SALIDA_SENALES
    SOUNDS=tuple(dict.fromkeys(name for _,name in SAVE_CUES+EXIT_CUES))

    def __init__(self,game,level,*,exiting=False):
        NotepadCinematicScene.__init__(self,game,level,saved=not exiting,exiting=exiting)
        self.art=DJShuffleArt(game.assets);self.actor_cache={};self.terrain=level.spotify_art
        if self.terrain:self.terrain.draw(self.frozen,level,show_ui=False)
        self.desktop_frame=None
        if exiting:
            self.desktop_frame=pygame.Surface(game.presentation.get_size())
            self.desktop.draw_presentation(self.desktop_frame)

    def _finish(self):
        if self.finished:return
        self.level.dj_release=None
        NotepadCinematicScene._finish(self)

    def on_enter(self):
        super().on_enter()
        if not self.exiting:self.game.audio.play_music('spotify_restored.wav',loop=False)

    def on_exit(self):
        if self.game.audio.current_music=='spotify_restored.wav':self.game.audio.stop_music()
        super().on_exit()

    def _defeat(self,surface,background,frozen):
        t=self.time;scale=surface.get_width()/480
        self._stage(surface,background)
        if t<4.2:
            progress=max(0,min(1,(t-1.4)/2.2))
            if self.game.reduce_effects:progress=float(progress>=.5)
            self._actor(surface,5,(275,224),145,alpha=round(255*(1-progress)))
            for i in range(7):
                height=round((18+i%3*9)*(1-progress))
                if height:surface.fill('#87E7C7',(round((70+i*10)*scale),round((220-height)*scale),round(6*scale),round(height*scale)))
            return 'Pix: Se acabó.' if t<1.4 else 'DJ Shuffle: No… mi mezcla.'
        if t<7:
            self._cursor(surface,1,pointing=True)
            return 'Cursor: La salida ya responde.'
        surface.blit(frozen,(0,0));return 'Pix: Vamos.'

    def _door(self,surface,scale):
        if self.terrain:self.terrain.sprite(surface,3,pygame.Rect(115,35,250,200),(0,0),scale)
        else:pygame.draw.rect(surface,'#B69A62',(143*scale,35*scale,194*scale,200*scale),max(1,round(2*scale)))

    def _leave(self,surface,background):
        return RecycleEndingScene._leave(self,surface,background)

    def _aperture(self,surface,desktop,progress,scale):
        top=69-51*progress
        for y in range(round(top),235,2):
            curve=min(1,max(0,(y-top)/(235-top))/.28)
            half=53*sin(curve*pi/2)
            half+=progress*(240-half)
            opening=pygame.Rect(round((240-half)*scale),round(y*scale),
                                max(1,round(2*half*scale)),round(min(2,235-y)*scale))
            surface.blit(desktop,opening,opening)
            if progress<1:
                for x in (opening.left,opening.right):surface.fill('#B99B6C',(x,opening.top,max(1,round(scale)),opening.h))

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        line=self._leave(surface,background) if self.exiting else self._defeat(surface,background,frozen)
        width,height=surface.get_size();scale=width/480
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
