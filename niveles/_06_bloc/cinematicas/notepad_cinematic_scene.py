"""Bloc en primera persona: entrada al papel y guardado de intercambio.txt."""
from niveles._06_bloc import config as cfg
from math import sin
import pygame
import settings as s
from general.core import save
from general.scenes.base_scene import Scene
from general.ui.pov_arms import PovArms
from niveles._05_escritorio.arte.cursor_art import CursorArt


class NotepadCinematicScene(Scene):
    BACKGROUND = 'art/cinematicas/bloc_papel_pov_v1.png'
    ENTRY_FLAG = 'notepad_entry'
    SAVE_FLAG = 'notepad_saved_cinematic'
    EXIT_FLAG = 'notepad_exit'
    ENTRY_DURATION = cfg.BLOC_CINEMATICA_ESCENA_ENTRADA_DURACION
    SAVE_DURATION = cfg.BLOC_CINEMATICA_ESCENA_GUARDADO_DURACION
    EXIT_DURATION = cfg.BLOC_CINEMATICA_ESCENA_SALIDA_DURACION
    ENTRY_CUES = cfg.BLOC_CINEMATICA_ESCENA_ENTRADA_SENALES
    SAVE_CUES = cfg.BLOC_CINEMATICA_ESCENA_GUARDADO_SENALES
    EXIT_CUES = cfg.BLOC_CINEMATICA_ESCENA_SALIDA_SENALES

    SOURCES = (BACKGROUND, *PovArms.SOURCES, 'art/escritorio/cursor_fuente_v1.png')
    SOUNDS = tuple(dict.fromkeys(name for _, name in ENTRY_CUES + SAVE_CUES + EXIT_CUES))

    def __init__(self, game, level, *, saved: bool = False, exiting: bool = False) -> None:
        super().__init__(game)
        self.level, self.saved, self.exiting = level, saved, exiting
        self.duration = self.EXIT_DURATION if exiting else self.SAVE_DURATION if saved else self.ENTRY_DURATION
        self.flag = self.EXIT_FLAG if exiting else self.SAVE_FLAG if saved else self.ENTRY_FLAG
        self.cues = self.EXIT_CUES if exiting else self.SAVE_CUES if saved else self.ENTRY_CUES
        self.time = 0.0
        self.finished = False
        self.channels = []
        self.hands = PovArms(game.assets)
        self.cursor = CursorArt(game.assets)
        self.background = game.assets.image(self.BACKGROUND)
        self.frozen = pygame.Surface(game.presentation.get_size())
        if not level.draw_presentation(self.frozen):
            logical = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO))
            level.draw(logical)
            pygame.transform.scale(logical, self.frozen.get_size(), self.frozen)
        self.scaled = {}
        self.desktop = None
        if exiting:
            from niveles._05_escritorio.escena import DesktopScene
            self.desktop = DesktopScene(game)

    def on_enter(self) -> None:
        pause=getattr(self.level,'pause_music',None)
        if pause:pause()
        self.game.audio.stop_music(fade_ms=120)

    def on_exit(self) -> None:
        for channel in self.channels:
            channel.stop()
            channel.set_volume(1)
        self.channels.clear()

    def _play(self, name: str) -> None:
        sound = self.game.assets.sound(f'sounds/{name}') if self.game.audio.enabled else None
        if sound:
            sound.set_volume(self.game.audio.sfx_volume)
            channel = sound.play()
            if channel:
                channel.set_volume(1)
                self.channels.append(channel)

    def _finish(self) -> None:
        if self.finished:
            return
        self.finished = True
        if self.flag not in self.game.save['flags']:
            self.game.save['flags'].append(self.flag)
        if self.exiting:
            self.game.save['level'] = 'desktop'
        save.write(self.game.save)
        self.game.scenes.pop()
        if self.exiting:
            self.game.scenes.replace(self.desktop)
        else:
            self.level._play_level_music()

    def update(self, dt: float) -> None:
        if self.finished:
            return
        before = self.time
        self.time = min(self.duration, self.time + max(0, dt))
        if self.game.input.pressed('pause'):
            self._finish()
            return
        for at, name in self.cues:
            if before < at <= self.time:
                self._play(name)
        if self.time >= self.duration - 1e-8:
            self.time = self.duration
            self._finish()

    def _layers(self, size):
        if size not in self.scaled:
            if len(self.scaled) >= 2:
                self.scaled.clear()
            frames = []
            for frame in self.cursor.frames:
                cropped = frame.subsurface(frame.get_bounding_rect(min_alpha=200))
                height = round(size[1] * .29)
                frames.append(pygame.transform.scale(cropped, (round(cropped.get_width()*height/cropped.get_height()), height)))
            self.scaled[size] = (pygame.transform.scale(self.background, size),
                                 pygame.transform.scale(self.frozen, size), tuple(frames))
        return self.scaled[size]

    def _label(self, surface, text, center, size=14, color='#FFF1CC') -> None:
        scale = surface.get_width() / s.ANCHO_INTERNO
        font = self.game.assets.font(None, max(1, round(size * scale)))
        image = font.render(text, False, color)
        surface.blit(image, image.get_rect(center=(round(center[0]*scale), round(center[1]*scale))))

    def _cursor(self, surface, progress: float, *, pointing: bool = False) -> None:
        image = self._layers(surface.get_size())[2][3 if pointing else 0]
        width, height = surface.get_size()
        progress = max(0, min(1, progress))
        if self.game.reduce_effects:
            progress = float(progress >= .5)
        progress = progress * progress * (3 - 2 * progress)
        bob = 0 if self.game.reduce_effects else sin(self.time * 3) * height * .006
        surface.blit(image, image.get_rect(midbottom=(round(width * (1.13 - .36*progress)),
                                                       round(height * .66 + bob))))

    def _paper(self, surface) -> None:
        width, height = surface.get_size()
        phase = 0 if self.game.reduce_effects else max(0, min(1, (self.time - 1.8) / 2.6))
        for index in range(3):
            x = width * (.12 + index * .34 - phase * .2)
            y = height * (.8 - index * .14 - phase * .18)
            points = [(x, y), (x + width*.12, y-height*.025),
                      (x + width*.14, y+height*.03), (x+width*.01, y+height*.05)]
            pygame.draw.polygon(surface, '#FFF1CC', points)
            pygame.draw.lines(surface, '#8294AC', False, points[:3], max(1, round(width/480)))
            for row in range(2):
                pygame.draw.line(surface, '#8294AC', (x+width*.025, y+height*(.007+row*.012)),
                                 (x+width*.08, y+height*(.007+row*.012)), max(1, round(width/480)))

    def _file(self, surface) -> None:
        scale = surface.get_width() / s.ANCHO_INTERNO
        commit = self.time >= 3.1
        rect = pygame.Rect(93, 61, 294, 135)
        arrival = max(0, min(1, (self.time - 1.5) / .8))
        handoff = max(0, min(1, (self.time - 6.1) / 1.3))
        if self.game.reduce_effects:
            arrival, handoff = (float(value >= .5) for value in (arrival, handoff))
        rect.y += round(100 * (1 - arrival))
        # El papel pasa hacia Cursor; el jugador conserva tiempo para explorar al volver.
        rect = rect.inflate(-round(214 * handoff), -round(91 * handoff))
        rect.center = (round(240 + 104 * handoff), round(rect.centery + 7 * handoff))
        card = pygame.Surface((294, 135))
        card.fill('#25364B')
        card.fill('#F6F4ED', (2, 2, 290, 131))
        card.fill('#D9E2ED', (2, 2, 290, 24))
        font = self.game.assets.font(None, 16)
        small = self.game.assets.font(None, 13)
        card.blit(small.render('BLOC DE NOTAS', False, '#344B63'), (12, 8))
        title = font.render('intercambio.txt', False, '#172C45')
        card.blit(title, title.get_rect(center=(147, 48)))
        for i, letter in enumerate('GUARDAR'):
            color = '#B8DDC8' if commit or i < 6 else '#FFE3A0'
            box = pygame.Rect(57+i*26, 69, 23, 24)
            card.fill(color, box)
            text = font.render(letter, False, '#172C45')
            card.blit(text, text.get_rect(center=box.center))
        status = small.render('Archivo guardado' if commit else 'Confirmando archivo...', False, '#215A4A')
        card.blit(status, status.get_rect(center=(147, 115)))
        dest = pygame.Rect(*(round(v * scale) for v in rect))
        surface.blit(pygame.transform.scale(card, dest.size), dest)

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_presentation(surface)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        background, frozen, _ = self._layers(surface.get_size())
        time = self.time
        reduced = self.game.reduce_effects
        if self.exiting:
            self.desktop.draw_presentation(surface)
            progress = max(0, min(1, time / (self.EXIT_DURATION - .2)))
            if reduced:
                progress = float(progress >= .5)
            icon = next(icon for icon in self.desktop.icons if icon.key == 'notepad')
            width, height = surface.get_size()
            scale = width / 480
            target = pygame.Rect(round(icon.rect.x*scale), round(icon.rect.y*scale),
                                 round(icon.rect.w*scale), round(icon.rect.h*scale))
            rect = surface.get_rect()
            rect.size = (max(1, round(width+(target.w-width)*progress)),
                         max(1, round(height+(target.h-height)*progress)))
            rect.center = (round(width/2+(target.centerx-width/2)*progress),
                           round(height/2+(target.centery-height/2)*progress))
            if progress < 1:
                surface.blit(pygame.transform.scale(frozen, rect.size), rect)
            line = 'Documento cerrado. El escritorio te espera.'
        elif self.saved:
            if time < 1.5:
                surface.blit(frozen, (0, 0))
            elif time < 8.5:
                surface.blit(background, (0, 0))
                gesture = min(1, max(0, (time-1.5)/1.3))
                if reduced:
                    gesture = float(gesture >= .5)
                self.hands.draw(surface, gesture, time, reduced,
                                bottom=.87, roots=((.025, 1.13), (.98, 1.13)))
                self._file(surface)
                self._cursor(surface, (time-5.3)/1.1, pointing=time >= 7.4)
            else:
                surface.blit(frozen, (0, 0))
            line = ('Pix: Ya está.' if time < 1.5 else
                    'Pix: ¿Intercambio... de qué?' if time < 5.7 else
                    'Cursor: Perfecto. Un paso más.' if time < 8.7 else 'La salida esta abierta.')
        else:
            if time < 1.8:
                surface.blit(background, (0, 0))
                # Dos hojas se apartan: apertura con acción, sin zoom de una imagen fija.
                p = float(time >= .9) if reduced else min(1, time/1.8)
                width, height = surface.get_size()
                for sign in (-1, 1):
                    x = width/2 + sign*width*p/2
                    rect = pygame.Rect(round(x-width/2 if sign < 0 else x), 0, width//2, height)
                    surface.fill('#F6F4ED', rect)
                    pygame.draw.line(surface, '#8294AC', rect.topright if sign < 0 else rect.topleft,
                                     rect.bottomright if sign < 0 else rect.bottomleft, 2)
            elif time < 7.2:
                surface.blit(background, (0, 0))
                self._paper(surface)
                gesture = max(0, 1 - (time-1.8)/1.5)
                if reduced:
                    gesture = float(gesture >= .5)
                self.hands.draw(surface, gesture, time, reduced, bottom=.87,
                                roots=((.025, 1.13), (.98, 1.13)), angles=(-3-gesture*7, -3+gesture*9))
                self._cursor(surface, (time-2.3)/1.2, pointing=True)
            else:
                surface.blit(frozen, (0, 0))
            line = ('Bloc de notas' if time < 1.8 else
                    'Cursor: Aquí, las palabras sostienen el mundo.' if time < 4.8 else
                    'Pix: Entonces... tendré que subir.' if time < 7.2 else 'Busca GUARDAR.')
        scale = surface.get_width()/480
        surface.fill('#080E1B', (0, 0, surface.get_width(), round(18*scale)))
        surface.fill('#080E1B', (0, round(235*scale), surface.get_width(), round(35*scale)))
        self._label(surface, line, (240, 249), 14)
        self._label(surface, 'Esc / Start: omitir', (422, 264), 8, '#9FB7C9')
        return True
