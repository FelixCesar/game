"""Umbral de Chrome: página sin conexión, apertura y carrera desde los ojos de Pix."""
from niveles._07_chrome import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from general.ui.pov_arms import PovArms


class OfflineEntryScene(NotepadCinematicScene):
    BACKGROUND = 'art/cinematicas/offline_desierto_pov_v1.png'
    ENTRY_FLAG = 'offline_entry'
    ENTRY_DURATION = cfg.SIN_CONEXION_ENTRADA_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.SIN_CONEXION_ENTRADA_ESCENA_ENTRADA_SENALES
    SOURCES = (BACKGROUND, *PovArms.SOURCES, 'art/escritorio/cursor_fuente_v1.png')
    SOUNDS = tuple(dict.fromkeys(name for _, name in ENTRY_CUES))

    def __init__(self, game, level) -> None:
        super().__init__(game, level)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        background, frozen, _ = self._layers(surface.get_size())
        width, height = surface.get_size()
        scale = width / 480
        time, reduced = self.time, self.game.reduce_effects
        if time < 3:
            surface.fill('#F1F2F3')
            surface.fill('#D8DDE3', (0, 18*scale, width, 25*scale))
            self._label(surface, 'Chrome / Sin conexión', (180, 30), 14, '#344B63')
            self._label(surface, 'No hay conexión a internet', (240, 105), 21, '#535B64')
            self._label(surface, 'ERR_INTERNET_DISCONNECTED', (240, 132), 12, '#7B8793')
            progress = max(0, min(1, (time-2)/1))
            if reduced:
                progress = float(progress >= .5)
            y = round(168*scale)
            pygame.draw.line(surface, '#535B64', (0, y), (width, y), max(1, round(2*scale)))
            opening = round(height*.25*progress)
            if opening:
                clip = surface.get_clip()
                surface.set_clip((0, y-opening, width, opening*2))
                surface.blit(background, (0, 0))
                surface.set_clip(clip)
            line = 'Pix: Otra puerta cerrada...'
        elif time < 8.2:
            surface.blit(background, (0, 0))
            guard = float(time >= 6)
            if not reduced:
                guard = max(0, min(1, (time-6)/.6))
            roots = ((.025, 1.13), (.98, 1.13))
            self.hands.draw(surface, guard, time, reduced, bottom=.87, roots=roots,
                            angles=(-5+guard*12, -3+guard*4))
            self._cursor(surface, (time-3)/1.1, pointing=time < 6)
            if not reduced and time < 6:
                for index in range(5):
                    x = round(((index*.21 - time*.15) % 1)*width)
                    y = round(height*(.76+index*.025))
                    pygame.draw.line(surface, '#A5AFBA', (x, y), (x+round(10*scale), y), max(1, round(scale)))
            line = ('Cursor: Sigue. La conexión está al otro lado.' if time < 6 else
                    'Pix: ¿Y si tampoco hay salida aquí?')
        else:
            surface.blit(frozen, (0, 0))
            line = 'La carrera empieza. Espacio / A: saltar.'
        surface.fill('#080E1B', (0, 0, width, round(18*scale)))
        surface.fill('#080E1B', (0, round(235*scale), width, round(35*scale)))
        self._label(surface, line, (240, 249), 14)
        self._label(surface, 'Esc / Start: omitir', (422, 264), 8, '#9FB7C9')
        return True
