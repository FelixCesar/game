"""Mapa de tiles: capas por nombre, consultas de colisión y dibujo."""

from dataclasses import dataclass, field
from pathlib import Path

import pygame
import pytmx

import settings as s

T = s.TAMANO_BALDOSA
SOLID_LAYERS = ("solid", "glitch_walls")  # glitch_walls es sólida salvo con Clip
BEHIND_PLAYER = ("background", "solid", "platforms", "glitch_walls", "hazards")
IN_FRONT = ("foreground",)

# Rejilla [fila][columna]: la imagen del tile o None. En pruebas basta un valor verdadero.
Grid = list[list[pygame.Surface | bool | None]]


@dataclass
class MapObject:
    type: str
    name: str
    rect: pygame.Rect
    properties: dict = field(default_factory=dict)


class Tilemap:
    def __init__(
        self, cols: int, rows: int, layers: dict[str, Grid], objects: list[MapObject] = ()
    ) -> None:
        self.cols = cols
        self.rows = rows
        self.layers = layers
        self.objects = list(objects)
        self._inverted_cache: dict[pygame.Surface, pygame.Surface] = {}

    @classmethod
    def from_tmx(cls, path: Path) -> "Tilemap":
        """Necesita una ventana abierta (pytmx convierte las imágenes)."""
        tmx = pytmx.load_pygame(str(path))
        layers: dict[str, Grid] = {}
        objects: list[MapObject] = []
        for layer in tmx.layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                grid: Grid = [[None] * tmx.width for _ in range(tmx.height)]
                for x, y, image in layer.tiles():
                    grid[y][x] = image
                layers[layer.name] = grid
            elif isinstance(layer, pytmx.TiledObjectGroup):
                for obj in layer:
                    # Tiled 1.9+ puede guardar el tipo como "class"
                    kind = obj.type or getattr(obj, "class", None) or ""
                    rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
                    objects.append(MapObject(kind, obj.name or "", rect, dict(obj.properties)))
        return cls(tmx.width, tmx.height, layers, objects)

    @property
    def width(self) -> int:
        return self.cols * T

    @property
    def height(self) -> int:
        return self.rows * T

    def tiles_in(self, layer: str, rect: pygame.Rect) -> list[pygame.Rect]:
        """Rectángulos de los tiles ocupados de `layer` que tocan `rect`."""
        grid = self.layers.get(layer)
        if not grid:
            return []
        x0, x1 = max(0, rect.left // T), min(self.cols - 1, (rect.right - 1) // T)
        y0, y1 = max(0, rect.top // T), min(self.rows - 1, (rect.bottom - 1) // T)
        return [
            pygame.Rect(x * T, y * T, T, T)
            for y in range(y0, y1 + 1)
            for x in range(x0, x1 + 1)
            if grid[y][x]
        ]

    def solids_in(self, rect: pygame.Rect, glitch_walls: bool = True) -> list[pygame.Rect]:
        """Con `glitch_walls=False` (Clip activo) solo cuenta la capa `solid`."""
        layers = SOLID_LAYERS if glitch_walls else ("solid",)
        return [tile for layer in layers for tile in self.tiles_in(layer, rect)]

    def draw(
        self,
        surface: pygame.Surface,
        offset: tuple[int, int],
        layers: tuple[str, ...],
        invert: tuple[str, ...] = (),
    ) -> None:
        """Dibuja solo los tiles visibles; las capas en `invert` salen con colores invertidos."""
        ox, oy = offset
        view = pygame.Rect(ox, oy, surface.get_width(), surface.get_height())
        for name in layers:
            grid = self.layers.get(name)
            if not grid:
                continue
            for tile in self.tiles_in(name, view):
                if name == "hazards":
                    dest = tile.move(-ox, -oy)
                    for index in range(3):
                        left = dest.left + index * T // 3
                        right = dest.left + (index + 1) * T // 3 - 1
                        points = ((left, dest.bottom - 1), ((left + right) // 2, dest.top),
                                  (right, dest.bottom - 1))
                        pygame.draw.polygon(surface, "#D6D9EA", points)
                        pygame.draw.polygon(surface, s.COLOR_CONTORNO, points, 1)
                    continue
                image = grid[tile.y // T][tile.x // T]
                if isinstance(image, pygame.Surface):
                    if name in invert:
                        image = self._inverted(image)
                    surface.blit(image, (tile.x - ox, tile.y - oy))

    def _inverted(self, image: pygame.Surface) -> pygame.Surface:
        if image not in self._inverted_cache:
            inv = image.copy()
            pixels = pygame.surfarray.pixels3d(inv)
            pixels[:] = 255 - pixels
            del pixels
            self._inverted_cache[image] = inv
        return self._inverted_cache[image]
