"""Pestañas que se cierran, una voz que continúa y revelación desde la vista de Pix."""
from niveles._14_youtube import config as cfg
from copy import copy
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._14_youtube.arte.ghost_tab_art import GhostTabArt


class GhostIntroScene(NotepadCinematicScene):
    BACKGROUND = 'art/campaign/fondos_atlas_v1.png'
    ENTRY_FLAG = 'youtube_boss_intro'
    ENTRY_DURATION = cfg.FANTASMA_INTRODUCCION_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.FANTASMA_INTRODUCCION_ESCENA_ENTRADA_SENALES
    SOUNDS = tuple(dict.fromkeys(name for _,name in ENTRY_CUES))
    SOURCES = (BACKGROUND,*NotepadCinematicScene.SOURCES[1:])

    def __init__(self, game, level, boss):
        super().__init__(game,level)
        source = self.background
        w,h = source.get_size()
        self.background = source.subsurface((0,round(2*h/3),w//2,h-round(2*h/3)))
        self.boss = boss
        self.actor = copy(boss)
        self.actor.rect = pygame.Rect(220,122,36,36)
        self.actor.target = pygame.Rect(0,0,0,0)
        self.actor.active = True
        self.actor.state = 'listen'
        self.art = GhostTabArt(game.assets)

    def _finish(self):
        if self.finished:return
        self.finished = True
        if self.flag not in self.game.save['flags']:self.game.save['flags'].append(self.flag)
        save.write(self.game.save)
        self.game.scenes.pop()
        self.level._start_ghost_boss()

    def _window(self,surface,index,x,y):
        scale = surface.get_width()/480
        rect = pygame.Rect(round(x*scale),round(y*scale),round(142*scale),round(83*scale))
        pygame.draw.rect(surface,'#25243C',rect,border_radius=round(3*scale))
        pygame.draw.rect(surface,'#C785AE',rect,max(1,round(scale)),border_radius=round(3*scale))
        pygame.draw.line(surface,'#C785AE',(rect.x,rect.y+15*scale),(rect.right,rect.y+15*scale),max(1,round(scale)))
        self._label(surface,f'Pestaña {index+1}',(x+55,y+8),10)
        self._label(surface,'x',(x+132,y+8),11,'#FF9DB9')
        if index == self.actor.audible_tab:
            for bar in range(9):
                height = (5+(bar%3)*4)*scale
                pygame.draw.rect(surface,'#FFE3A2',(rect.x+(30+bar*9)*scale,rect.y+58*scale-height,4*scale,height))
        else:
            self._label(surface,'Sin reproducción',(x+71,y+45),10,'#BDB2CF')

    def draw_presentation(self,surface):
        background,frozen,_ = self._layers(surface.get_size())
        t,reduced = self.time,self.game.reduce_effects
        scale = surface.get_width()/480
        surface.blit(background,(0,0))
        if t < 2.4:
            for index in range(3):self._window(surface,index,18+index*151,64+index*13)
            self.hands.draw(surface,0,t,reduced,bottom=.87,roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
            line = 'Pix: ¿Cuál de estas pestañas sigue sonando?'
        elif t < 6:
            closed = min(3,1+int((t-2.4)/1.1))
            for index in range(closed,3):
                self._window(surface,index,55+index*105,72+index*20)
            if closed == 3:
                self._label(surface,'La señal continúa…',(240,118),19,'#FFE3A2')
            line = 'Pix: Las cerré todas… ¿por qué no se calla?'
        elif t < 7.8:
            p = min(1,(t-6)/.7)
            if reduced:p = float(p>=.5)
            self.actor.rect = pygame.Rect(220,round(80+42*p),36,36)
            self.art.draw(surface,self.actor,(118,65),scale*2,t,reduced)
            self.hands.draw(surface,1,t,reduced,bottom=.88,roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
            line = 'Pestaña Fantasma: Yo no necesito una ventana.'
        else:
            surface.blit(frozen,(0,0))
            self.actor.rect = self.boss.rect.copy()
            self.art.draw(surface,self.actor,self.level.camera.offset,scale,t,reduced)
            box = self.level.TAB_CONSOLE.move(-self.level.camera.offset[0],-self.level.camera.offset[1])
            terminal = pygame.Rect(*(round(v*scale) for v in box))
            pygame.draw.rect(surface,'#3B2948',terminal)
            pygame.draw.rect(surface,'#EF9AB8',terminal,max(1,round(scale)))
            self._label(surface,'SILENCIAR',(box.centerx,box.top-6),9,'#EFBCD3')
            line = 'Cursor: Esquiva. Q/E busca la que suena; W la silencia.'
        width,height = surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
