"""Autocorrector desarmado y salida subjetiva de Word al mismo escritorio jugable."""
from niveles._08_word import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._08_word.cinematicas.word_entry_scene import WordEntryScene


class WordEndingScene(NotepadCinematicScene):
    BACKGROUND = WordEntryScene.BACKGROUND
    SAVE_FLAG = 'word_defeat'
    EXIT_FLAG = 'word_exit'
    SAVE_DURATION = cfg.WORD_CIERRE_ESCENA_GUARDADO_DURACION
    EXIT_DURATION = cfg.WORD_CIERRE_ESCENA_SALIDA_DURACION
    SAVE_CUES = cfg.WORD_CIERRE_ESCENA_GUARDADO_SENALES
    EXIT_CUES = cfg.WORD_CIERRE_ESCENA_SALIDA_SENALES
    SOURCES = WordEntryScene.SOURCES
    SOUNDS = tuple(dict.fromkeys(name for _, name in SAVE_CUES + EXIT_CUES))

    def __init__(self, game, level, *, exiting=False):
        super().__init__(game, level, saved=not exiting, exiting=exiting)
        self.art = level.word_art
        self.pieces = []
        frame = self.art.frames[3]
        for y in range(0, frame.get_height(), 64):
            for x in range(0, frame.get_width(), 64):
                rect = pygame.Rect(x, y, min(64, frame.get_width()-x), min(64, frame.get_height()-y))
                image = frame.subsurface(rect)
                if image.get_bounding_rect(min_alpha=200).w:
                    self.pieces.append((image, rect))
        self.actor_cache = {}
        self.desktop_frame = None
        if exiting:
            # El último plano muestra exactamente la escena que recibe el control.
            self.desktop_frame = pygame.Surface(game.presentation.get_size())
            self.desktop.draw_presentation(self.desktop_frame)

    def _actor(self, surface, index, breakup=0):
        scale = surface.get_width()/480
        factor = 116*scale/self.art.reference
        pivot = self.art.pivots[index]
        anchor = pygame.Vector2(318*scale, 114*scale)
        if self.game.reduce_effects:
            breakup = float(breakup >= .5)
        if breakup >= 1:
            return
        entries = self.pieces if breakup else [(self.art.frames[index], self.art.frames[index].get_rect())]
        for number, (image, rect) in enumerate(entries):
            key = (index, number, surface.get_size(), bool(breakup))
            if key not in self.actor_cache:
                self.actor_cache[key] = pygame.transform.scale(image, (max(1, round(rect.w*factor)), max(1, round(rect.h*factor))))
            # Cada hoja se suelta en un instante distinto: evita separar el cuerpo en franjas.
            delay = ((number*7) % 11)*.025 if breakup else 0
            loose = max(0, min(1, (breakup-delay)/(1-delay)))
            displacement = pygame.Vector2(((rect.centerx-pivot.x)*.8 + (number*13 % 9-4)*28)*loose,
                                          700*loose*loose + (number*5 % 7-3)*35*loose)
            position = anchor + (pygame.Vector2(rect.topleft)-pivot+displacement)*factor
            surface.blit(self.actor_cache[key], (round(position.x), round(position.y)))

    def _defeat(self, surface, background, frozen):
        time = self.time
        scale = surface.get_width()/480
        surface.blit(background, (0, 0))
        if time < 7.5:
            index = 1 if time < .8 else 2 if time < 2.4 else 3
            breakup = max(0, min(1, (time-4.3)/2.6))
            self._actor(surface, index, breakup)
            card = pygame.Rect(round(28*scale), round(102*scale), round(170*scale), round(65*scale))
            surface.fill('#FFF7E6', card)
            pygame.draw.rect(surface, '#185ABD', card, max(1, round(2*scale)))
            self._label(surface, 'DOCUMNETO', (113, 122), 21, '#25364B')
            if time >= 1.5:
                pygame.draw.line(surface, '#A63D52', (round(44*scale), round(129*scale)),
                                 (round(181*scale), round(129*scale)), max(1, round(2*scale)))
                self._label(surface, 'NO SE PUEDE CORREGIR', (113, 151), 11, '#A63D52')
            line = ('Autocorrector: Última corrección.' if time < 2.4 else
                    'Autocorrector: Corrección... imposible.' if time < 4.3 else
                    'Pix: Ya no puedes borrar nuestro camino.')
        elif time < 10:
            self._cursor(surface, 1, pointing=True)
            self.hands.draw(surface, .6, time, self.game.reduce_effects, bottom=.87,
                            roots=((.025, 1.13), (.98, 1.13)), angles=(2, 0))
            card = pygame.Rect(round(145*scale), round(69*scale), round(190*scale), round(105*scale))
            surface.fill('#FFF7E6', card)
            pygame.draw.rect(surface, '#287C74', card, max(1, round(3*scale)))
            self._label(surface, 'DOCUMENTO LIBERADO', (240, 101), 17, '#287C74')
            self._label(surface, 'La salida vuelve a existir.', (240, 143), 12, '#25364B')
            line = 'Cursor: Sigue. Antes de que intenten cerrarlo otra vez.'
        else:
            surface.blit(frozen, (0, 0))
            line = 'Camina hasta la salida. El escritorio está al otro lado.'
        return line

    def _leave(self, surface, background):
        time = self.time
        width, height = surface.get_size()
        scale = width/480
        desktop = self.desktop_frame
        if desktop.get_size() != surface.get_size():
            desktop = pygame.transform.scale(desktop, surface.get_size())
        surface.blit(desktop, (0, 0))
        progress = max(0, min(1, (time-1.7)/3))
        if self.game.reduce_effects:
            progress = float(progress >= .5)
        # Dos hojas se apartan a los lados; nunca se encoge el mundo como una ventana.
        half = width//2
        shift = round((half+1)*progress)
        surface.blit(background, (-shift, 0), pygame.Rect(0, 0, half, height))
        surface.blit(background, (half+shift, 0), pygame.Rect(half, 0, width-half, height))
        if time < 4.7:
            self.hands.draw(surface, progress, time, self.game.reduce_effects, bottom=.87,
                            roots=((.025, 1.13), (.98, 1.13)), angles=(4+progress*12, -3-progress*10))
            if progress < 1:
                for x in (half-shift, half+shift):
                    pygame.draw.line(surface, '#FFF7E6', (x, round(18*scale)), (x, round(235*scale)), max(1, round(3*scale)))
            line = 'Pix: Esta vez salgo por mi cuenta.'
        elif time < 6.5:
            line = 'Cursor: Aquí. Ya estás fuera del documento.'
        else:
            line = 'Pix: Seguimos.'
        return line

    def draw_presentation(self, surface):
        background, frozen, _ = self._layers(surface.get_size())
        line = self._leave(surface, background) if self.exiting else self._defeat(surface, background, frozen)
        width, height = surface.get_size()
        scale = width/480
        surface.fill('#080E1B', (0, 0, width, round(18*scale)))
        surface.fill('#080E1B', (0, round(235*scale), width, round(35*scale)))
        self._label(surface, line, (240, 249), 12)
        self._label(surface, 'Esc / Start: omitir', (422, 264), 8, '#9FB7C9')
        return True
