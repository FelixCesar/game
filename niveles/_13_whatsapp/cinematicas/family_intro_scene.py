"""Mensajes, avalancha de reenvíos y formación del Grupo Familiar desde Pix."""
from niveles._13_whatsapp import config as cfg
from copy import copy
import pygame

from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._13_whatsapp.arte.family_group_art import FamilyGroupArt


class FamilyIntroScene(NotepadCinematicScene):
    BACKGROUND = 'art/campaign/fondos_atlas_v1.png'
    ENTRY_FLAG = 'whatsapp_boss_intro'
    ENTRY_DURATION = cfg.FAMILIA_INTRODUCCION_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.FAMILIA_INTRODUCCION_ESCENA_ENTRADA_SENALES
    SOUNDS = tuple(dict.fromkeys(name for _, name in ENTRY_CUES))
    SOURCES = (BACKGROUND, *NotepadCinematicScene.SOURCES[1:])

    def __init__(self, game, level, boss):
        super().__init__(game, level)
        source = self.background
        w, h = source.get_size()
        self.background = source.subsurface((w//2, round(h/3), w-w//2, round(2*h/3)-round(h/3)))
        self.boss = boss
        self.actor = copy(boss)
        self.actor.rect = pygame.Rect(220, 132, 36, 36)
        self.actor.active = True
        self.actor.target = pygame.Rect(0, 0, 0, 0)
        self.actor.state = 'rest'
        self.art = FamilyGroupArt(game.assets)

    def _finish(self):
        if self.finished:
            return
        self.finished = True
        if self.flag not in self.game.save['flags']:
            self.game.save['flags'].append(self.flag)
        save.write(self.game.save)
        self.game.scenes.pop()
        self.level._start_family_boss()

    def _bubble(self, surface, rect, text, color='#80D8B5'):
        scale = surface.get_width()/480
        box = pygame.Rect(*(round(v*scale) for v in rect))
        pygame.draw.rect(surface, '#163D3D', box, border_radius=round(4*scale))
        pygame.draw.rect(surface, color, box, max(1, round(scale)), border_radius=round(4*scale))
        self._label(surface, text, (rect[0]+rect[2]/2, rect[1]+rect[3]/2), 11, color)

    def draw_presentation(self, surface):
        background, frozen, _ = self._layers(surface.get_size())
        t, reduced = self.time, self.game.reduce_effects
        scale = surface.get_width()/480
        surface.blit(background, (0, 0))
        if t < 2.1:
            self._bubble(surface, (100, 68, 280, 42), 'NO LE DES TUS PERMISOS')
            self._bubble(surface, (185, 126, 190, 32), 'Reenviado muchas veces', '#E5C38C')
            self.hands.draw(surface, 0, t, reduced, bottom=.87,
                            roots=((.025,1.13),(.98,1.13)), angles=(4,-2))
            line = 'Pix: Este mensaje ya lo había leído.'
        elif t < 4.5:
            p = min(1, (t-2.1)/2.4)
            for index in range(9):
                progress = min(1, max(0, p*2-index*.1))
                if reduced:progress = float(progress >= .5)
                start = -170 if index%2 == 0 else 480
                x = start+(154-start)*progress
                y = 35+(index%5)*32
                self._bubble(surface, (x,y,172,26), 'REENVIADO', '#C4B6E9' if index%2 else '#80D8B5')
            line = 'Grupo Familiar: ¡Que nadie salga del grupo!'
        elif t < 7.6:
            # Corte a los emisores: las tres burbujas convergen antes de abrir los ojos.
            p = min(1, (t-4.5)/1.7)
            if reduced:p = float(p >= .5)
            for index, text in enumerate(('Un audio…', 'Otro reenvío…', 'Otro más…')):
                x = 30+index*155+(145-index*155)*p
                self._bubble(surface, (x,55+index*26,135,29), text)
            if t >= 6.2:
                # Render directo a mayor escala; no se amplía una captura pequeña.
                self.actor.rect = pygame.Rect(220, 122, 36, 36)
                self.art.draw(surface, self.actor, (118, 65), scale*2, t, reduced)
                self.hands.draw(surface, 1, t, reduced, bottom=.88,
                                roots=((.025,1.13),(.98,1.13)), angles=(4,-2))
            line = 'Pix: No son mensajes. ¡Están atacando!'
        else:
            surface.blit(frozen, (0,0))
            self.actor.rect = self.boss.rect.copy()
            self.art.draw(surface, self.actor, self.level.camera.offset, scale, t, reduced)
            box = self.level.FAMILY_CONSOLE.move(-self.level.camera.offset[0], -self.level.camera.offset[1])
            terminal = pygame.Rect(*(round(v*scale) for v in box))
            pygame.draw.rect(surface, '#163F3D', terminal)
            pygame.draw.rect(surface, '#87E7C7', terminal, max(1, round(scale)))
            self._label(surface, 'ORIGINAL', (box.centerx, box.top-6), 9, '#87E7C7')
            box = terminal.inflate(round(6*scale), round(6*scale))
            pygame.draw.rect(surface, '#FFE3A2', box, max(1, round(scale)))
            line = 'Cursor: Esquiva, verifica el ORIGINAL y rompe el reenvío.'
        width, height = surface.get_size()
        surface.fill('#080E1B', (0,0,width,round(18*scale)))
        surface.fill('#080E1B', (0,round(235*scale),width,height-round(235*scale)))
        self._label(surface, line, (240,249), 11)
        self._label(surface, 'Esc / Start: omitir', (422,264), 8, '#9FB7C9')
        return True
