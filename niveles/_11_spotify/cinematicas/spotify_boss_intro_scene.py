"""Presentación de DJ Shuffle: poses, compás de ataque e inserto de la mesa."""
from niveles._11_spotify import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene
from niveles._11_spotify.arte.spotify_art import SpotifyArt
from niveles._11_spotify.arte.dj_shuffle_art import DJShuffleArt


class SpotifyBossIntroScene(RecycleBossIntroScene):
    BACKGROUND='art/spotify/fondo_v1.png'
    ENTRY_FLAG='spotify_dj_intro'
    ENTRY_DURATION = cfg.SPOTIFY_JEFE_INTRODUCCION_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.SPOTIFY_JEFE_INTRODUCCION_ESCENA_ENTRADA_SENALES
    SOURCES=(*SpotifyArt.SOURCES,*NotepadCinematicScene.SOURCES[1:])
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))

    def __init__(self,game,level,boss):
        NotepadCinematicScene.__init__(self,game,level)
        self.boss=boss;self.art=DJShuffleArt(game.assets);self.actor_cache={}
        self.terrain=level.spotify_art;self.cursor_left={}
        if self.terrain:self.terrain.draw(self.frozen,level,show_ui=False)

    def _finish(self):
        if self.finished:return
        self.finished=True
        if self.flag not in self.game.save['flags']:self.game.save['flags'].append(self.flag)
        save.write(self.game.save)
        self.boss.clock=self.level.time;self.boss.activate()
        self.game.scenes.pop()
        self.level._show_banner('Esquiva y pausa en la mesa durante el cuarto pulso')

    def _stage(self,surface,background):
        surface.blit(background,(0,0));scale=surface.get_width()/480
        if self.terrain:
            for x in range(0,480,128):self.terrain.sprite(surface,0,pygame.Rect(x,205,128,54),(0,0),scale)
        else:pygame.draw.line(surface,'#87E7C7',(0,224*scale),(surface.get_width(),224*scale),max(1,round(scale)))

    def _demo(self,surface):
        scale=surface.get_width()/480;t=self.time
        phase=min(3,int((t-4)/self.level.BEAT));color='#EB7978' if phase==2 else '#E6BA6A'
        pose=1 if phase<2 else 3 if phase==2 else 4 if t-5.875<self.boss.PAUSE_WINDOW else 0
        self._actor(surface,pose,(300,224),120)
        if phase<3:
            height=12 if phase==2 else 3
            for x in range(60,170,8):surface.fill(color,(round(x*scale),round((224-height)*scale),round(5*scale),round(height*scale)))
        for i in range(4):
            center=(round((92+i*30)*scale),round(80*scale))
            pygame.draw.circle(surface,'#87E7C7' if phase==3 else color,center,round(9*scale),0 if i==phase else max(1,round(scale)))
            self._label(surface,str(i+1),(92+i*30,80),10,'#102332' if i==phase else '#FFF1CC')
        guard=max(0,min(1,(t-5)/.3))
        if self.game.reduce_effects:guard=float(guard>=.5)
        self.hands.draw(surface,guard,t,self.game.reduce_effects,bottom=.87,
                        roots=((.025,1.13),(.98,1.13)),angles=(2+guard*5,-2))

    def _desk(self,surface):
        scale=surface.get_width()/480
        if self.terrain:self.terrain.sprite(surface,1,pygame.Rect(150,84,180,140),(0,0),scale)
        else:pygame.draw.rect(surface,'#B69A62',(150*scale,84*scale,180*scale,140*scale),max(1,round(2*scale)))
        elapsed=self.time-6.5;phase=int(elapsed/self.level.BEAT)%4
        open_window=phase==3 and elapsed%self.level.BEAT<self.boss.PAUSE_WINDOW
        color='#87E7C7' if open_window else '#E6BA6A'
        for x in (229,244):surface.fill(color,(round(x*scale),round(131*scale),round(7*scale),round(22*scale)))
        surface.fill('#101F30',(130*scale,53*scale,220*scale,22*scale))
        prompt='W / Arriba: PAUSA' if open_window else 'Ventana cerrada' if phase==3 else 'Espera el cuarto pulso'
        self._label(surface,prompt,(240,64),12,color)
        size=surface.get_size()
        if size not in self.cursor_left:self.cursor_left[size]=pygame.transform.flip(self._layers(size)[2][3],True,False)
        progress=min(1,(self.time-6.5)/.8)
        if self.game.reduce_effects:progress=float(progress>=.5)
        progress=progress*progress*(3-2*progress)
        image=self.cursor_left[size]
        surface.blit(image,image.get_rect(midbottom=(round(size[0]*(1.13-.36*progress)),round(size[1]*.66))))

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size());t=self.time;scale=surface.get_width()/480
        if t<1.5:
            surface.blit(frozen,(0,0));line='Pix: ¿Y esa mesa?'
        elif t<4:
            self._stage(surface,background)
            self._actor(surface,0 if t<2.2 else 1 if t<3.1 else 2,(260,224),145)
            line='DJ Shuffle: Mi escenario. Mis reglas.'
        elif t<6.5:
            self._stage(surface,background);self._demo(surface)
            line='DJ Shuffle: Sigue el compás… si puedes.'
        elif t<10:
            self._stage(surface,background);self._desk(surface)
            line='Cursor: En el cuarto pulso, pausa desde esa mesa.'
        else:
            surface.blit(frozen,(0,0));line='Pix: Entonces te haré guardar silencio.'
        width,height=surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
