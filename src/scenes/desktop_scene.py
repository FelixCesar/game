"""Hub del escritorio (Acto 2): la barra de tareas es el suelo y los íconos son plataformas.

Párate sobre un ícono y pulsa ↑ para abrirlo. El Cursor flota junto al ícono disponible.
"""

import math
import time

import pygame

import settings as s
from src.core import save
from src.entities.player import Player
from src.meta.fourth_wall import desktop_background
from src.scenes.base_scene import Scene
from src.scenes.dialog_scene import DialogScene
from src.scenes.pause_scene import PauseScene
from src.world.tilemap import Tilemap

T = s.TILE_SIZE
COLS, ROWS = s.INTERNAL_WIDTH // T, 17
FLOOR_ROW = 16
LABEL_FONT = 10
TOAST_FONT = 12

# (ícono, etiqueta, columna, fila, destino). Destino None = "próximamente".
ICONS = (
    ("notepad", "Bloc de notas", 3, 14, "notepad"),
    ("recycle_bin", "Papelera", 7, 12, None),
    ("word", "Word", 11, 10, None),
    ("excel", "Excel", 15, 8, None),
    ("spotify", "Spotify", 19, 10, None),
    ("whatsapp", "WhatsApp", 23, 12, None),
    ("chrome", "Google Chrome", 26, 14, "offline"),
)
SPAWN = (s.INTERNAL_WIDTH // 2 - 5, FLOOR_ROW * T - s.PLAYER_HITBOX[1])
CURSOR_SHAPE = [(0, 0), (0, 16), (4, 12), (7, 18), (9, 17), (6, 11), (11, 11)]


def draw_taskbar(surface: pygame.Surface, font: pygame.font.Font) -> None:
    """Barra de tareas: botón de inicio a la izquierda y la hora real a la derecha."""
    bar = pygame.Rect(0, FLOOR_ROW * T, surface.get_width(), s.TASKBAR_HEIGHT)
    surface.fill(s.COLOR_TASKBAR, bar)
    start = pygame.Rect(bar.x + 3, bar.y + 2, bar.h - 4, bar.h - 4)
    surface.fill(s.COLOR_WIN_BLUE, start)
    clock = font.render(time.strftime("%H:%M"), False, (255, 255, 255))
    surface.blit(clock, clock.get_rect(midright=(bar.right - 4, bar.centery)))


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
        self.background = background or desktop_background(game)
        self.icons = [Icon(*data) for data in ICONS]
        self.label_font = game.assets.font(None, LABEL_FONT)
        self.toast_font = game.assets.font(None, TOAST_FONT)
        self.tilemap = self._build_tilemap()
        self.time = 0.0
        self.sweep = -1.0  # progreso del barrido de Windows Defender (0-1); <0 = no hay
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
        self.player.loose_pixels = True
        for name in self.game.save["glitches"]:
            self.player.unlock(name)

    @property
    def fragments_collected(self) -> int:
        return len(self.game.save["fragments"])

    @property
    def fragments_total(self) -> int:
        return s.FRAGMENTS_PER_LEVEL * len(s.LEVEL_ORDER)

    # --- Bucle ---

    def on_enter(self) -> None:
        self.game.audio.play_music("desktop.ogg")
        flags = self.game.save["flags"]
        if "desktop_intro" not in flags:
            flags.append("desktop_intro")
            save.write(self.game.save)
            self.sweep = 0.0  # el barrido empieza al cerrar el diálogo (la escena estaba en pausa)
            self.game.scenes.push(DialogScene(self.game, self.game.assets.dialog("desktop_intro")))

    def _locked(self, icon: Icon) -> bool:
        return icon.key == "chrome" and "notepad_done" not in self.game.save["flags"]

    def _guide_target(self) -> Icon:
        """Ícono al que apunta el Cursor: el primero disponible."""
        return next(i for i in self.icons if i.target and not self._locked(i))

    def update(self, dt: float) -> None:
        inp = self.game.input
        if inp.pressed("pause"):
            self.game.scenes.push(PauseScene(self.game, self))
            return
        self.time += dt
        if self.sweep >= 0:
            self.sweep += dt / s.DEFENDER_SWEEP_TIME
            if self.sweep > 1:
                self.sweep = -1.0
        self.player.update(dt, inp, self.tilemap)
        if inp.pressed("interact"):
            icon = next((i for i in self.icons if i.under(self.player.rect)), None)
            if icon:
                self._open(icon)

    def _open(self, icon: Icon) -> None:
        if self._locked(icon):
            dialog = "chrome_locked"
        elif icon.target in s.LEVELS:
            from src.scenes.level_scene import LevelScene  # evita import circular

            self.game.scenes.push(LevelScene(self.game, icon.target))
            return
        elif icon.target:
            dialog = "notepad_soon"  # shortcut: el nivel no existe aún; llega en la fase 7
        else:
            dialog = "icon_soon"
        self.game.scenes.push(DialogScene(self.game, self.game.assets.dialog(dialog)))

    # --- Dibujo ---

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.background, (0, 0))
        for icon in self.icons:
            self._draw_icon(surface, icon)
        draw_taskbar(surface, self.toast_font)
        self._draw_cursor(surface)
        self.player.draw(surface, (0, 0))
        if self.sweep > 0:  # 0 = esperando a que se cierre el diálogo de bienvenida
            self._draw_sweep(surface)

    def _draw_icon(self, surface: pygame.Surface, icon: Icon) -> None:
        surface.blit(self.game.assets.image(f"ui/icon_{icon.key}.png"), icon.rect)
        if self._locked(icon) or not icon.target:
            lock = pygame.Rect(icon.rect.right - 5, icon.rect.bottom - 6, 5, 6)
            surface.fill(s.COLOR_PIX_PLUME, lock)  # candado
            pygame.draw.rect(surface, s.COLOR_OUTLINE, lock, 1)
        label = self.label_font.render(icon.label, False, (255, 255, 255))
        shadow = self.label_font.render(icon.label, False, (0, 0, 0))
        pos = label.get_rect(midtop=(icon.rect.centerx, icon.rect.bottom + 1))
        surface.blit(shadow, pos.move(1, 1))
        surface.blit(label, pos)

    def _draw_cursor(self, surface: pygame.Surface) -> None:
        target = self._guide_target()
        bob = s.CURSOR_BOB * math.sin(self.time * 3)
        x, y = target.rect.right + 2, target.rect.top - 14 + bob
        points = [(x + px, y + py) for px, py in CURSOR_SHAPE]
        pygame.draw.polygon(surface, (255, 255, 255), points)
        pygame.draw.polygon(surface, (0, 0, 0), points, 1)

    def _draw_sweep(self, surface: pygame.Surface) -> None:
        x = round(-20 + (surface.get_width() + 40) * self.sweep)
        beam = pygame.Surface((12, surface.get_height()), pygame.SRCALPHA)
        beam.fill((*s.COLOR_GLITCH_GREEN, 90))
        surface.blit(beam, (x, 0))
        text = self.toast_font.render("Windows Defender: analizando...", False, s.COLOR_TEXT)
        toast = text.get_rect(topright=(surface.get_width() - 4, 4)).inflate(8, 6)
        surface.fill(s.COLOR_WINDOW, toast)
        pygame.draw.rect(surface, s.COLOR_GLITCH_GREEN, toast, 1)
        surface.blit(text, text.get_rect(center=toast.center))
