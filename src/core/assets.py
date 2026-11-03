"""Carga de imágenes, sonidos y fuentes con caché y fallback."""

import logging
from pathlib import Path

import pygame

import settings as s

log = logging.getLogger(__name__)


class Assets:
    """Rutas relativas a `assets/`, p. ej. `assets.image("sprites/slime.png")`."""

    def __init__(self, root: Path = s.ASSETS_DIR) -> None:
        self.root = Path(root)
        self._images: dict[str, pygame.Surface] = {}
        self._sounds: dict[str, pygame.mixer.Sound | None] = {}
        self._fonts: dict[tuple[str | None, int], pygame.font.Font] = {}

    def image(self, rel: str) -> pygame.Surface:
        """Si falta el archivo devuelve un cuadro magenta y avisa una vez."""
        if rel not in self._images:
            try:
                img = pygame.image.load(self.root / rel)
                if pygame.display.get_surface():
                    img = img.convert_alpha()
            except (pygame.error, FileNotFoundError):
                log.warning("Imagen no encontrada: %s", rel)
                img = pygame.Surface((s.TILE_SIZE, s.TILE_SIZE))
                img.fill(s.COLOR_GLITCH_MAGENTA)
            self._images[rel] = img
        return self._images[rel]

    def sound(self, rel: str) -> pygame.mixer.Sound | None:
        """None si falta el archivo o no hay audio."""
        if rel not in self._sounds:
            sound = None
            if pygame.mixer.get_init():
                try:
                    sound = pygame.mixer.Sound(self.root / rel)
                except (pygame.error, FileNotFoundError):
                    log.warning("Sonido no encontrado: %s", rel)
            self._sounds[rel] = sound
        return self._sounds[rel]

    def font(self, rel: str | None, size: int) -> pygame.font.Font:
        """Fuente de `assets/`; si falta (o rel es None) usa la de Pygame."""
        key = (rel, size)
        if key not in self._fonts:
            path = self.root / rel if rel else None
            if path and not path.exists():
                log.warning("Fuente no encontrada: %s", rel)
                path = None
            self._fonts[key] = pygame.font.Font(path, size)
        return self._fonts[key]
