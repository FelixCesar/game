"""Hub del escritorio (Acto 2): la barra de tareas es el suelo y los íconos son plataformas.

Párate sobre un ícono y pulsa ↑ para abrirlo. El Cursor flota junto al ícono disponible.
"""
from niveles._05_escritorio import config as cfg

import math
import time

import pygame

import settings as s
from general.core import save
from general.core.timer import Timer
from general.entities.player import Player
from general.entities.character_art import (
    CHARACTER_STATES, animation_frames, character_frame, draw_character, draw_loose_pixels,
)
from general.meta.fourth_wall import desktop_background
from general.fx.particles import Particles
from general.scenes.base_scene import Scene
from general.scenes.dialog_scene import DialogScene
from general.scenes.pause_scene import PauseScene
from general.world.tilemap import Tilemap
from niveles._01_pradera.arte.pradera_art import PraderaArt
from niveles._05_escritorio.arte.desktop_art import DesktopArt
from niveles._05_escritorio.arte.cursor_art import CursorArt

T = s.TAMANO_BALDOSA
COLS, ROWS = s.ANCHO_INTERNO // T, 17
FLOOR_ROW = cfg.ESCENA_SUELO_FILA
LABEL_FONT = cfg.ESCENA_ETIQUETA_FUENTE
TOAST_FONT = cfg.ESCENA_AVISO_FUENTE

# (ícono, etiqueta, columna, fila, destino). Destino None = "próximamente".
ICONS = cfg.ESCENA_ICONOS
SPAWN = (s.ANCHO_INTERNO // 2 - 5, FLOOR_ROW * T - s.CAJA_COLISION_JUGADOR[1])
COMPLETION={'notepad':'notepad_done','chrome':'offline_done','word':'word_done',
            'excel':'excel_done','recycle_bin':'recycle_done','spotify':'spotify_done',
            'explorer':'explorer_done','whatsapp':'whatsapp_done','youtube':'youtube_done','root':'root_done'}


def draw_taskbar(surface: pygame.Surface, font: pygame.font.Font, icons: dict | None = None) -> None:
    """Barra de tareas: botón de inicio a la izquierda y la hora real a la derecha."""
    bar = pygame.Rect(0, FLOOR_ROW * T, surface.get_width(), cfg.BARRA_TAREAS_ALTO)
    surface.fill(s.COLOR_BARRA_TAREAS, bar)
    pygame.draw.line(surface, '#86A5B6', bar.topleft, (bar.right, bar.top), 1)
    pygame.draw.line(surface, '#344D68', (0, bar.top + 1), (bar.right, bar.top + 1), 1)
    start = pygame.Rect(surface.get_width() // 2 - 30, bar.y + 2, bar.h - 4, bar.h - 4)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        surface.fill('#56B9FF', (start.x + 1 + dx * 4, start.y + 1 + dy * 4, 3, 3))
    for index, image in enumerate((icons or {}).values()):
        surface.blit(image, (start.right + 5 + index * 16, bar.y + 2))
    clock = font.render(time.strftime("%H:%M"), False, (255, 255, 255))
    surface.blit(clock, clock.get_rect(midright=(bar.right - 4, bar.centery)))


def blit_scaled(surface: pygame.Surface, layer: pygame.Surface, scale: float) -> None:
    """Amplía solo la zona con contenido de una capa transparente (suele ser pequeña)."""
    area = layer.get_bounding_rect()
    if area.w and area.h:
        dest = pygame.Rect(*(round(value * scale) for value in area))
        surface.blit(pygame.transform.scale(layer.subsurface(area), dest.size), dest)


class Icon:
    def __init__(self, key: str, label: str, col: int, row: int, target: str | None) -> None:
        self.key, self.label, self.target = key, label, target
        self.rect = pygame.Rect(col * T, row * T, T, T)

    def under(self, player_rect: pygame.Rect) -> bool:
        """Pix está encima del ícono (o delante de él)."""
        return pygame.Rect(self.rect.x - 2, self.rect.y - T, T + 4, 2 * T).colliderect(player_rect)


class DesktopScene(Scene):
    def __init__(self, game, background: pygame.Surface | None = None) -> None:
        super().__init__(game)
        self.background = background or desktop_background(game, game.presentation.get_size())
        self.icon_art = DesktopArt(game.assets)
        self.cursor_art = CursorArt(game.assets)
        self.icons = [Icon(*data) for data in ICONS]
        self.label_font = game.assets.font(None, LABEL_FONT)
        self.toast_font = game.assets.font(None, TOAST_FONT)
        self.character = game.save["character"]
        self.animations = {
            state: animation_frames(game.assets, self.character, state)
            for state in CHARACTER_STATES
        }
        self.tilemap = self._build_tilemap()
        self.time = 0.0
        self.sweep = -1.0  # progreso del barrido de Windows Defender (0-1); <0 = no hay
        self.scan_notice = Timer(1.2)
        self.scan_started = False
        self.restart()

    def _build_tilemap(self) -> Tilemap:
        solid = [[row == FLOOR_ROW for _ in range(COLS)] for row in range(ROWS)]
        platforms = [[False] * COLS for _ in range(ROWS)]
        for icon in self.icons:
            platforms[icon.rect.y // T][icon.rect.x // T] = True
        return Tilemap(COLS, ROWS, {"solid": solid, "platforms": platforms})

    # --- Para PauseScene ---

    def restart(self) -> None:
        self.player = Player(SPAWN, self.game.assets)
        from general.core.configuration import apply_player_tuning
        apply_player_tuning(self.player, 'desktop')
        # Las etiquetas se dibujan encima del Cursor; evitarlas desviaría demasiado el seguimiento.
        self.cursor_obstacles = [icon.rect.copy() for icon in self.icons]
        self.cursor_pos = pygame.Vector2(self._cursor_goal(
            (self.player.rect.centerx - 40, self.player.rect.top - 48)).topleft)
        self.particles = Particles()
        self.player.loose_pixels = True
        for name in self.game.save["glitches"]:
            self.player.unlock(name)

    @property
    def fragments_collected(self) -> int:
        return len(self.game.save["fragments"])

    @property
    def fragments_total(self) -> int:
        return s.FRAGMENTOS_POR_NIVEL * len(s.NIVELES)

    # --- Bucle ---

    def on_enter(self) -> None:
        self.game.audio.play_music("desktop.wav")
        flags = self.game.save["flags"]
        if "desktop_intro" not in flags:
            flags.append("desktop_intro")
            save.write(self.game.save)
            self.sweep = 0.0  # el barrido empieza al cerrar el diálogo (la escena estaba en pausa)
            self.game.scenes.push(DialogScene(self.game, self.game.assets.dialog("desktop_intro")))

    def _locked(self, icon: Icon) -> bool:
        requirement = {'chrome': 'notepad_done', 'word': 'offline_done', 'excel':'word_done', 'recycle_bin':'excel_done','spotify':'recycle_done', 'explorer':'spotify_done', 'whatsapp':'explorer_done', 'youtube':'whatsapp_done', 'root':'youtube_done'}.get(icon.key)
        return requirement is not None and requirement not in self.game.save['flags']

    def _guide_target(self) -> Icon | None:
        """Próximo objetivo de historia, conservando las apps ya completadas accesibles."""
        flags = self.game.save['flags']
        if 'root_done' in flags:return None
        for flag, key in (('youtube_done', 'root'), ('whatsapp_done', 'youtube'),
                          ('explorer_done', 'whatsapp'), ('spotify_done', 'explorer')):
            if flag in flags:return next(i for i in self.icons if i.key==key)
        if 'recycle_done' in flags:return next(i for i in self.icons if i.key=='spotify')
        key = 'recycle_bin' if 'excel_done' in flags else 'excel' if 'word_done' in flags else 'word' if 'offline_done' in flags else 'chrome' if 'notepad_done' in flags else 'notepad'
        return next(i for i in self.icons if i.key == key)

    def update(self, dt: float) -> None:
        inp = self.game.input
        if inp.pressed("pause"):
            self.game.scenes.push(PauseScene(self.game, self))
            return
        self.time += dt
        self.scan_notice.update(dt)
        if self.sweep >= 0:
            if not self.scan_started:
                self.scan_started = True
                self.game.audio.play_sfx('defender_scan.wav')
            self.sweep += dt / cfg.DEFENSOR_BARRIDO_TIEMPO
            if self.sweep > 1:
                self.sweep = -1.0
                self.scan_notice.start()
                self.game.audio.play_sfx('defender_clear.wav')
        was_grounded, fall_speed = self.player.on_ground, self.player.vel.y
        self.player.update(dt, inp, self.tilemap)
        self.game.audio.movement_feedback(self.player, was_grounded, fall_speed)
        desired = (self.player.rect.centerx - self.player.facing * 40,
                   self.player.rect.top - 48 + min(0, self.player.vel.y * .1))
        goal = pygame.Vector2(self._cursor_goal(desired).topleft)
        motion = (goal - self.cursor_pos) * (1 - math.exp(-cfg.CURSOR_SEGUIMIENTO_RESPUESTA * dt))
        if motion.length() > cfg.CURSOR_SEGUIMIENTO_VELOCIDAD * dt:
            motion.scale_to_length(cfg.CURSOR_SEGUIMIENTO_VELOCIDAD * dt)
        self.cursor_pos += motion
        self.particles.movement_feedback(
            self.player, was_grounded, fall_speed, dt, self.game.reduce_effects
        )
        self.particles.update(dt)
        if inp.pressed("interact"):
            icon = next((i for i in self.icons if i.under(self.player.rect)), None)
            if icon:
                self._open(icon)

    def _open(self, icon: Icon) -> None:
        if icon.target in s.NIVELES and not self._locked(icon):
            from general.scenes.levels import open_level  # evita import circular

            # replace: la pila queda [menú, escena actual]; el nivel vuelve con otro replace
            destination = open_level(self.game, icon.target)
            if icon.target=='spotify':
                from niveles._11_spotify.cinematicas.spotify_entry_scene import SpotifyEntryScene
                if (SpotifyEntryScene.ENTRY_FLAG not in self.game.save['flags']
                        and not any(f.startswith('spotify_') for f in self.game.save['flags'])
                        and not any(f.startswith('spotify:') for f in self.game.save['fragments'])):
                    origin=pygame.Surface(self.game.presentation.get_size());self.draw_presentation(origin)
                    self.game.scenes.replace(destination)
                    self.game.scenes.push(SpotifyEntryScene(self.game,destination,origin,icon.rect));return
            if icon.target == 'recycle':
                from niveles._10_papelera.cinematicas.recycle_entry_scene import RecycleEntryScene
                if (RecycleEntryScene.ENTRY_FLAG not in self.game.save['flags']
                        and 'recycle_done' not in self.game.save['flags']
                        and not any(a.restored for a in destination.archives)):
                    origin=pygame.Surface(self.game.presentation.get_size())
                    self.draw_presentation(origin)
                    self.game.scenes.replace(destination)
                    self.game.scenes.push(RecycleEntryScene(self.game,destination,origin,icon.rect))
                    return
            if icon.target == 'notepad':
                from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
                if NotepadCinematicScene.ENTRY_FLAG not in self.game.save['flags']:
                    self.game.scenes.replace(destination)
                    self.game.scenes.push(NotepadCinematicScene(self.game, destination))
                    return
            if icon.target == 'excel':
                from niveles._09_excel.cinematicas.excel_entry_scene import ExcelEntryScene
                if ExcelEntryScene.ENTRY_FLAG not in self.game.save['flags']:
                    self.game.scenes.replace(destination)
                    self.game.scenes.push(ExcelEntryScene(self.game,destination))
                    return
            if icon.target == 'word':
                from niveles._08_word.cinematicas.word_entry_scene import WordEntryScene
                if WordEntryScene.ENTRY_FLAG not in self.game.save['flags']:
                    self.game.scenes.replace(destination)
                    self.game.scenes.push(WordEntryScene(self.game, destination))
                    return
            if icon.target == 'offline':
                from niveles._07_chrome.cinematicas.offline_entry_scene import OfflineEntryScene
                if OfflineEntryScene.ENTRY_FLAG not in self.game.save['flags']:
                    self.game.scenes.replace(destination)
                    self.game.scenes.push(OfflineEntryScene(self.game, destination))
                    return
            self.game.scenes.replace(destination)
            return
        if icon.key=='spotify' and self._locked(icon):
            self.game.scenes.push(DialogScene(self.game,['Restaura el Archivo Corrupto de Papelera para entrar en Spotify.']));return
        required_app = {'explorer': 'Spotify', 'whatsapp': 'Explorador',
                        'youtube': 'WhatsApp', 'root': 'YouTube'}.get(icon.key)
        if required_app and self._locked(icon):
            self.game.scenes.push(DialogScene(self.game, [f'Completa {required_app} para abrir {icon.label}.']))
            return
        dialog = ("recycle_locked" if icon.key == "recycle_bin" else "excel_locked" if icon.key == "excel" else "word_locked" if icon.key == "word" else "chrome_locked") if self._locked(icon) else "icon_soon"
        self.game.scenes.push(DialogScene(self.game, self.game.assets.dialog(dialog)))

    # --- Dibujo ---

    def draw(self, surface: pygame.Surface) -> None:
        self._draw_world(surface)
        self.player.draw(surface, (0, 0))
        if self.sweep > 0 or self.scan_notice.active:
            self._draw_sweep(surface)

    def _draw_world(self, surface: pygame.Surface) -> None:
        surface.blit(pygame.transform.scale(self.background, surface.get_size()), (0, 0))
        self.particles.draw(surface, (0, 0))
        self._draw_cursor(surface)
        for icon in self.icons:
            self._draw_icon(surface, icon)
        self._draw_target(surface)
        draw_taskbar(surface, self.toast_font, self.icon_art.taskbar)

    def _scaled_background(self, size: tuple[int, int]) -> pygame.Surface:
        """El fondo al tamaño de la ventana, calculado una vez por tamaño."""
        if self.background.get_size() == size:
            return self.background
        if getattr(self, "_bg_cache", (None,))[0] != size:
            self._bg_cache = (size, pygame.transform.scale(self.background, size))
        return self._bg_cache[1]

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        scale = surface.get_width() / s.ANCHO_INTERNO
        surface.blit(self._scaled_background(surface.get_size()), (0, 0))
        cursor_layer = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO), pygame.SRCALPHA)
        cursor = self._draw_cursor(cursor_layer, draw_character=False)
        blit_scaled(surface, cursor_layer, scale)
        target=self._guide_target()
        self.cursor_art.draw(surface, cursor, self.player, self.time,
                             bool(target and target.under(self.player.rect)), self.game.reduce_effects, scale)
        protected = []
        for icon in self.icons:
            protected.append(self.icon_art.draw(surface, icon, self._locked(icon), scale,
                                               completed=COMPLETION.get(icon.key) in self.game.save['flags']))
        layer = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO), pygame.SRCALPHA)
        self.particles.draw(layer, (0, 0))
        self._draw_target(layer)
        draw_taskbar(layer, self.toast_font, self.icon_art.taskbar)
        blit_scaled(surface, layer, scale)
        frame = character_frame(self.animations, self.player, self.game.reduce_effects)
        body = draw_character(
            surface, frame, (self.player.rect.centerx * scale, self.player.rect.bottom * scale),
            18 * scale, self.player.facing,
        )
        protected.append(pygame.Rect(*(round(value * scale) for value in cursor)))
        blocked = protected
        draw_loose_pixels(surface, body, self.time, scale, self.game.reduce_effects, blocked)
        if sword := self.player.sword_rect():
            rect = pygame.Rect(*(round(v * scale) for v in sword))
            PraderaArt._draw_sword_arc(surface, rect, self.player.facing, scale)
        if self.sweep > 0 or self.scan_notice.active:
            overlay = pygame.Surface(layer.get_size(), pygame.SRCALPHA)
            self._draw_sweep(overlay)
            blit_scaled(surface, overlay, scale)
        return True

    def _draw_icon(self, surface: pygame.Surface, icon: Icon) -> pygame.Rect:
        return self.icon_art.draw(surface, icon, self._locked(icon), 1,
                                  completed=COMPLETION.get(icon.key) in self.game.save['flags'])

    def _cursor_goal(self, desired, protected=None) -> pygame.Rect:
        box = pygame.Rect(round(desired[0]), round(desired[1]), 40, 34)
        bounds = pygame.Rect(2, 2, s.ANCHO_INTERNO - 4, FLOOR_ROW * T - 4)
        obstacles = [self.player.rect.inflate(10, 10),
                     *(self.cursor_obstacles if protected is None else protected)]
        for dx, dy in ((0, 0), (0, -16), (-32, 0), (32, 0), (0, -40), (-48, -24), (48, -24), (0, -72)):
            candidate = box.move(dx, dy).clamp(bounds)
            if not any(candidate.colliderect(rect) for rect in obstacles):
                return candidate
        return box.clamp(bounds)

    def _draw_cursor(self, surface: pygame.Surface, *, draw_character=True) -> pygame.Rect:
        target = self._guide_target()
        bob = 0 if self.game.reduce_effects else cfg.CURSOR_OSCILACION_AMPLITUD * math.sin(self.time * cfg.CURSOR_OSCILACION_FRECUENCIA)
        box = pygame.Rect(round(self.cursor_pos.x), round(self.cursor_pos.y + bob), 40, 34)
        box.clamp_ip(pygame.Rect(2, 2, s.ANCHO_INTERNO - 4, FLOOR_ROW * T - 4))
        if draw_character:
            self.cursor_art.draw(surface, box, self.player, self.time,
                                 bool(target and target.under(self.player.rect)), self.game.reduce_effects, 1)
        direction = pygame.Vector2(target.rect.center) - pygame.Vector2(box.center) if target else pygame.Vector2()
        if direction.length_squared() > 0:
            direction = direction.normalize()
            center = pygame.Vector2(box.right - 4, box.centery)
            tip = center + direction * 3
            back = center - direction * 3
            side = pygame.Vector2(-direction.y, direction.x) * 2
            pygame.draw.polygon(surface, '#55DFED', [tip, back + side, back - side])
        return box

    def _draw_target(self, surface):
        target = self._guide_target()
        if target:
            pygame.draw.rect(surface, '#FFE08A' if target.under(self.player.rect) else '#55DFED', target.rect, 1)
        panel=pygame.Rect(8,8,214,51)
        surface.fill('#172B45',panel);surface.fill('#87E7C7' if target is None else '#55DFED',(8,8,2,51))
        count=sum(flag in self.game.save['flags'] for flag in COMPLETION.values())
        lines=(f'Tramos completados: {count}/{len(COMPLETION)}',f'Objetivo: {target.label}','W/Arriba: abrir aplicación') if target else (
            'Recorrido disponible completado','Cursor desconectado','W/Arriba: volver a explorar')
        for index,text in enumerate(lines):
            image=self.toast_font.render(text,False,'#87E7C7' if index==0 else '#E2EDF5')
            surface.blit(image,(16,15+index*13))

    def _draw_sweep(self, surface: pygame.Surface) -> None:
        scanning = self.sweep >= 0
        if scanning and not self.game.reduce_effects:
            x = round(-24 + (surface.get_width() + 48) * self.sweep)
            beam = pygame.Surface((24, FLOOR_ROW * T), pygame.SRCALPHA)
            for column in range(24):
                beam.fill((80, 205, 255, round(45 * column / 23)), (column, 0, 1, beam.get_height()))
            surface.blit(beam, (x - 24, 0))
            line = pygame.Surface((1, FLOOR_ROW * T), pygame.SRCALPHA)
            line.fill((130, 235, 255, 120))
            surface.blit(line, (x, 0))
        toast = pygame.Rect(surface.get_width() - 190, 8, 184, 58)
        surface.fill('#0E1726', toast.move(2, 2))
        surface.fill('#1C2D43', toast)
        accent = '#66D6FF' if scanning else '#90E2BA'
        pygame.draw.rect(surface, '#45617C', toast, 1)
        surface.fill(accent, (toast.x, toast.y, 2, toast.h))
        cx, cy = toast.x + 18, toast.y + 23
        shield = [(cx, cy - 13), (cx + 11, cy - 9), (cx + 9, cy + 5),
                  (cx, cy + 13), (cx - 9, cy + 5), (cx - 11, cy - 9)]
        pygame.draw.polygon(surface, '#218ADF', shield)
        pygame.draw.polygon(surface, '#85DFFF', shield, 1)
        if not scanning:
            pygame.draw.lines(surface, 'white', False, [(cx - 5, cy), (cx - 1, cy + 4), (cx + 6, cy - 5)], 2)
        for index, text in enumerate(('Windows Defender',
                                      'Analizando archivo...' if scanning else 'Análisis terminado',
                                      'Exploración del escritorio')):
            label = self.toast_font.render(text, False, '#F2F7FF' if index == 0 else '#B6CCDE')
            surface.blit(label, (toast.x + 35, toast.y + 7 + index * 12))
        track = pygame.Rect(toast.x + 35, toast.bottom - 9, toast.w - 43, 3)
        surface.fill('#0D1C2D', track)
        fill = track.copy()
        fill.w = round(track.w * (min(1, self.sweep) if scanning else 1))
        surface.fill(accent, fill)
