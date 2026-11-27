"""Montaje de archivo: umbral, registro humano, guardián y liberación."""
from niveles._12_explorador import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._12_explorador.arte.indexador_art import IndexadorArt


class ExplorerCinematicScene(NotepadCinematicScene):
    BACKGROUND = 'art/explorador/fondos_v1.png'
    SOURCES = (BACKGROUND, IndexadorArt.SOURCE, *NotepadCinematicScene.SOURCES[1:])
    ENTRY_CUES = cfg.EXPLORADOR_CINEMATICA_ESCENA_ENTRADA_SENALES
    SOUNDS = tuple(name for _,name in ENTRY_CUES)

    def __init__(self, game, level, mode):
        super().__init__(game, level)
        self.mode = mode
        self.flag = 'explorer_v3_movie_' + mode
        self.duration = 8.0
        self.actor = IndexadorArt(game.assets)
        # Planos distintos de la arquitectura original; sin ampliar la imagen congelada.
        self.background = level.explorer_art.backgrounds['inicio' if mode=='entry' else 'origen']

    def _finish(self):
        if self.finished:
            return
        self.finished = True
        flags = self.game.save['flags']
        if self.flag not in flags:
            flags.append(self.flag)
        if self.mode == 'discovery':
            if self.level.DISCOVERY_FLAG not in flags:
                flags.append(self.level.DISCOVERY_FLAG)
            self.level._start_indexador()
        elif self.mode == 'defeat':
            for flag in (self.level.BOSS_FLAG, self.level.ORIGIN_FLAG):
                if flag not in flags:
                    flags.append(flag)
            self.level.word_done = True
            self.level._show_banner('Registro libre. Vuelve por el atajo de Versiones')
        save.write(self.game.save)
        self.game.scenes.pop()
        self.level._play_level_music()

    def draw_presentation(self, surface):
        background, _, _ = self._layers(surface.get_size())
        surface.blit(background, (0,0))
        scale = surface.get_width()/480
        t = self.time
        if self.mode == 'entry':
            if t < 2.4:
                # La puerta se abre en dos hojas y revela la arquitectura interior.
                p = float(t>=1.1) if self.game.reduce_effects else min(1,t/2.2)
                for side in (-1,1):
                    x = 240 + side*(60+180*p)
                    self.level.explorer_art.sprite(surface, 4,
                        pygame.Rect(round((x-70)*scale),round(30*scale),round(140*scale),round(204*scale)))
                line = 'Pix: ¿Todo esto… cabe dentro de una carpeta?'
            elif t < 4.6:
                self.hands.draw(surface, 0,t,self.game.reduce_effects,bottom=.87)
                line = 'Cursor: Aquí cada puerta conserva un camino.'
            else:
                self._cursor(surface, min(1,(t-4.6)/1.3), pointing=True)
                line = 'Cursor: Proyecto NULL. Busca de dónde vienes.'
        elif self.mode == 'discovery':
            if t < 2.4:
                self.level.explorer_art.sprite(surface,5,pygame.Rect(round(205*scale),round(55*scale),round(70*scale),round(140*scale)))
                self.hands.draw(surface,0,t,self.game.reduce_effects,bottom=.87)
                line = 'REGISTRO DE ORIGEN / sesión humana: activa'
            elif t < 4.6:
                self._cursor(surface,1)
                line = 'Pix: No nací aquí. Cursor… ¿tú lo sabías?'
            elif t < 6.1:
                self._cursor(surface,1,pointing=True)
                line = 'Cursor: Primero salgamos del archivo.'
            else:
                p = float(t>=6.7) if self.game.reduce_effects else min(1,(t-6.1)/1.2)
                self.actor.pose(surface,0 if p<.65 else 1,(280*scale,(340-115*p)*scale),125*scale)
                line = 'INDEXADOR: referencia externa. Salida denegada.'
        else:
            if t < 2.4:
                self.actor.pose(surface,6 if t<1 else 7,(240*scale,220*scale),130*scale)
                line = 'El índice se rompe. El registro sigue intacto.'
            elif t < 4.6:
                self.level.explorer_art.sprite(surface,5,pygame.Rect(round(210*scale),round(65*scale),round(60*scale),round(125*scale)))
                self.hands.draw(surface,0,t,self.game.reduce_effects,bottom=.87)
                line = 'Pix: Una sesión humana… tiene que haber alguien fuera.'
            else:
                self._cursor(surface,1,pointing=True)
                line = 'Cursor: Conserva ese recuerdo. Busquemos una voz.'
        width,height = surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,height-round(235*scale)))
        self._label(surface,line,(240,249),14)
        self._label(surface,'Esc / Start: omitir',(420,264),8,'#9FB7C9')
        return True
