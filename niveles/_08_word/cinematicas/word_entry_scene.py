"""Entrada de Word: el puente se corrige, Pix pierde apoyo y Cursor revela el fallo."""
from niveles._08_word import config as cfg
from types import SimpleNamespace
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from general.ui.pov_arms import PovArms
from niveles._08_word.arte.word_art import WordArt


class WordEntryScene(NotepadCinematicScene):
    BACKGROUND = WordArt.SOURCES[0]
    ENTRY_FLAG = 'word_entry'
    ENTRY_DURATION = cfg.WORD_ENTRADA_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.WORD_ENTRADA_ESCENA_ENTRADA_SENALES
    SOURCES = (*WordArt.SOURCES, *PovArms.SOURCES, 'art/escritorio/cursor_fuente_v1.png')
    SOUNDS = tuple(dict.fromkeys(name for _, name in ENTRY_CUES))

    def __init__(self, game, level):
        super().__init__(game, level)
        self.art = level.word_art

    def _bridge(self, surface, time):
        width, height = surface.get_size()
        layer = pygame.Surface((480, 270), pygame.SRCALPHA)
        falling = max(0, min(1, (time - 4.2) / 1.1))
        if self.game.reduce_effects:
            falling = float(falling >= .5)
        for index in range(5):
            gone = time >= 3.6 + index * .2
            x = 70 + index * 75
            y = 186 - index * 16
            if gone:
                y += round(150 * falling)
                x += round((index - 2) * 12 * falling)
            box = pygame.Rect(x, y, 64, 12)
            if not gone or falling < 1:
                self.art._paper(layer, box, 'camino')
            if 3.6 <= time < 4.2 and index >= 2:
                pygame.draw.line(layer, '#A63D52', box.midleft, box.midright, 3)
        surface.blit(pygame.transform.scale(layer, (width, height)), (0, 0))

    def draw_presentation(self, surface):
        background, frozen, _ = self._layers(surface.get_size())
        width, height = surface.get_size()
        scale = width / 480
        time = self.time
        reduced = self.game.reduce_effects
        if time < 2.2:
            surface.fill('#185ABD')
            paper = pygame.Rect(round(55*scale), round(55*scale), round(370*scale), round(150*scale))
            surface.fill('#FFF7E6', paper)
            self._label(surface, 'REVISION AUTOMATICA', (240, 85), 19, '#185ABD')
            self._label(surface, 'Una salida para Pix.', (240, 125), 20, '#25364B')
            if time >= 1.1:
                pygame.draw.line(surface, '#A63D52', (round(145*scale), round(127*scale)),
                                 (round(335*scale), round(127*scale)), max(1, round(3*scale)))
                self._label(surface, 'Salida no autorizada.', (240, 161), 17, '#A63D52')
            line = 'Pix: ¿Ahora también deciden lo que puedo escribir?'
        elif time < 5.5:
            surface.blit(background, (0, 0))
            self._bridge(surface, time)
            guard = max(0, min(1, (time - 3.6) / .6))
            if reduced:
                guard = float(guard >= .5)
            self.hands.draw(surface, guard, time, reduced, bottom=.87,
                            roots=((.025, 1.13), (.98, 1.13)), angles=(-5 + guard*13, -3 + guard*8))
            line = 'Cursor: ¡Atrás! Está borrando el camino.' if time >= 3.6 else 'Pix: Las páginas... se están moviendo.'
        elif time < 8.6:
            surface.blit(background, (0, 0))
            # Plano independiente del jefe; jamás desplaza la entidad del mapa.
            pose = 'warn' if time < 6.6 else 'cast' if time < 7.5 else 'idle'
            actor = SimpleNamespace(rect=pygame.Rect(165, 65, 48, 48), facing=-1,
                                    flash=SimpleNamespace(active=False), state=pose)
            self.art._boss(surface, actor, (0, 0), scale*1.8)
            card = pygame.Rect(round(55*scale), round(120*scale), round(220*scale), round(47*scale))
            surface.fill('#FFF7E6', card)
            self._label(surface, 'CAMINO' if time < 6.6 else 'ELIMINADO', (165, 143), 23,
                        '#25364B' if time < 6.6 else '#A63D52')
            if time >= 6.6:
                pygame.draw.line(surface, '#A63D52', card.midleft, card.midright, max(1, round(3*scale)))
            line = 'Autocorrector: Todo error será eliminado.'
        elif time < 10.7:
            surface.blit(background, (0, 0))
            panel = pygame.Rect(round(55*scale), round(101*scale), round(300*scale), round(75*scale))
            surface.fill('#FFF7E6', panel)
            pygame.draw.rect(surface, '#185ABD', panel, max(1, round(2*scale)))
            self._cursor(surface, (time - 8.6) / .5, pointing=True)
            self._label(surface, 'ERROR   /   ERROOR', (205, 125), 24, '#25364B')
            self._label(surface, 'Esquiva. Después golpea la errata.', (205, 155), 15, '#185ABD')
            line = 'Cursor: Una palabra mal escrita puede bloquear su corrección.'
        else:
            surface.blit(frozen, (0, 0))
            line = 'Pix: Entonces vamos a equivocarnos a propósito.'
        surface.fill('#080E1B', (0, 0, width, round(18*scale)))
        surface.fill('#080E1B', (0, round(235*scale), width, round(35*scale)))
        self._label(surface, line, (240, 249), 12)
        self._label(surface, 'Esc / Start: omitir', (422, 264), 8, '#9FB7C9')
        return True
