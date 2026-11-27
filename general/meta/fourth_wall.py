"""Romper la cuarta pared: captura del escritorio, nombre de usuario y sacudir la ventana.

Cada función tiene un plan B para que el juego nunca falle por permisos o plataforma.
La captura solo se usa en memoria para dibujar el fondo; nunca se guarda en disco.
"""
from general.core.resources import resource_path

import getpass
import logging
import os
import random
import ctypes
import sys

import pygame

import settings as s
from general.core.timer import Timer

log = logging.getLogger(__name__)

USERNAME_MAX = 16
FALLBACK_NAME = "Jugador"


def capture_desktop(size: tuple[int, int]) -> pygame.Surface | None:
    """Captura de la pantalla real escalada a `size`, o None si no se puede."""
    try:
        from PIL import ImageGrab

        shot = ImageGrab.grab().convert("RGB")
    except Exception:  # sin soporte (Linux sin X, permisos, etc.): se usa el fondo falso
        log.info("No se pudo capturar el escritorio; se usa un fondo falso")
        return None
    surf = pygame.image.frombytes(shot.tobytes(), shot.size, "RGB")
    return pygame.transform.smoothscale(surf, size)


def fake_wallpaper(size: tuple[int, int]) -> pygame.Surface:
    """Wallpaper pixelado y respaldo básico si falta el recurso."""
    try:
        source = pygame.image.load(resource_path('art/escritorio/fondo_v1.png', s.CARPETA_RECURSOS))
        return pygame.transform.scale(source, size)
    except (FileNotFoundError, pygame.error):
        pass
    w, h = size
    surf = pygame.Surface(size)
    top, bottom = (0x0B, 0x3D, 0x91), s.COLOR_WINDOWS_AZUL
    for y in range(h):
        t = y / max(h - 1, 1)
        surf.fill([round(a + (b - a) * t) for a, b in zip(top, bottom)], (0, y, w, 1))
    pygame.draw.ellipse(surf, (0x1F, 0x8F, 0xE8), (-w // 4, h * 2 // 3, w, h))
    pygame.draw.ellipse(surf, (0x3A, 0xA8, 0xF0), (w // 3, h * 3 // 4, w, h))
    return surf


def system_wallpaper(size: tuple[int, int]) -> pygame.Surface | None:
    """Lee el wallpaper configurado de este Windows, sin copiarlo ni capturar ventanas."""
    if sys.platform != 'win32':
        return None
    try:
        from ctypes import wintypes
        query = ctypes.WinDLL('user32', use_last_error=True).SystemParametersInfoW
        query.argtypes = (wintypes.UINT, wintypes.UINT, ctypes.c_void_p, wintypes.UINT)
        query.restype = wintypes.BOOL
        path = ctypes.create_unicode_buffer(32768)
        if not query(0x0073, len(path), path, 0) or not path.value:
            return None
        source = pygame.image.load(path.value)
        ratio = max(size[0] / source.get_width(), size[1] / source.get_height())
        image = pygame.transform.smoothscale(source, (max(size[0], round(source.get_width() * ratio)),
                                                      max(size[1], round(source.get_height() * ratio))))
        result = pygame.Surface(size)
        result.blit(image, image.get_rect(center=result.get_rect().center))
        return result
    except (OSError, AttributeError, pygame.error):
        log.info('Wallpaper del sistema no disponible; se usa el fondo de respaldo')
        return None


def desktop_background(game, size=None) -> pygame.Surface:
    """Wallpaper de esta PC; la captura completa conserva su opción explícita."""
    size = size or (s.ANCHO_INTERNO, s.ALTO_INTERNO)
    shot = capture_desktop(size) if game.option("desktop_capture") else None
    return shot or system_wallpaper(size) or fake_wallpaper(size)


def get_username() -> str:
    """Nombre de usuario de la PC, recortado; "Jugador" si no se puede leer."""
    try:
        name = os.getlogin()
    except OSError:
        try:
            name = getpass.getuser()
        except Exception:  # getpass puede lanzar errores variados según la plataforma
            name = ""
    name = "".join(c for c in name if c.isprintable()).strip()[:USERNAME_MAX]
    return name or FALLBACK_NAME


class WindowShaker:
    """Mueve la ventana real del juego. `available` es False en pantalla completa o sin soporte."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.timer = Timer()
        self.intensity = 0
        self.origin: tuple[int, int] | None = None
        if not s.PANTALLA_COMPLETA:
            try:
                self.origin = pygame.display.get_window_position()
            except pygame.error:
                self.origin = None

    @property
    def available(self) -> bool:
        return self.origin is not None

    def start(self, intensity: int, duration: float) -> None:
        self.intensity = intensity
        self.timer.start(duration)

    def stop(self) -> None:
        if self.available and self.timer.active:
            try:
                pygame.display.set_window_position(self.origin)
            except pygame.error:
                self.origin = None
        self.timer.stop()
        self.intensity = 0

    def update(self, dt: float) -> None:
        if not self.available or not self.timer.active:
            return
        self.timer.update(dt)
        try:
            if self.timer.active:
                amp = self.intensity
                dx, dy = self.rng.randint(-amp, amp), self.rng.randint(-amp, amp)
                pygame.display.set_window_position((self.origin[0] + dx, self.origin[1] + dy))
            else:
                pygame.display.set_window_position(self.origin)  # siempre vuelve a su sitio
        except pygame.error:
            self.origin = None
