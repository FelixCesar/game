"""Páginas móviles de Word y adaptador de colisiones de una sola aplicación."""
from math import cos, tau, isfinite
import pygame
from general.world.tilemap import Tilemap

class MovingPage:

    def __init__(self, obj) -> None:
        self.rect = obj.rect.copy()
        if self.rect.w <= 0 or self.rect.h <= 0:
            raise ValueError('La página debe tener tamaño positivo')
        self.origin = pygame.Vector2(self.rect.topleft)
        self.distance = float(obj.properties.get('distance', 112))
        self.period = float(obj.properties.get('period', 4))
        if not isfinite(self.distance) or not isfinite(self.period) or self.period <= 0:
            raise ValueError('El periodo de la página debe ser positivo')
        self.axis = str(obj.properties.get('axis', 'x'))
        if self.axis not in ('x', 'y'):
            raise ValueError('Eje de página desconocido')
        self.time = 0.0

    def update(self, dt: float) -> None:
        self.time = (self.time + max(0, dt)) % self.period
        shift = self.distance * (1 - cos(tau * self.time / self.period)) / 2
        position = self.origin + ((shift, 0) if self.axis == 'x' else (0, shift))
        self.rect.topleft = (round(position.x), round(position.y))

class WordTilemap(Tilemap):

    def __init__(self, source, pages) -> None:
        super().__init__(source.cols, source.rows, source.layers, source.objects)
        self.pages = pages

    def tiles_in(self, layer: str, rect: pygame.Rect) -> list[pygame.Rect]:
        tiles = super().tiles_in(layer, rect)
        if layer == 'platforms':
            tiles += [page.rect for page in self.pages if page.rect.colliderect(rect)]
        return tiles


def move_pages(pages,player,dt):
    for page in pages:
        old=page.rect.copy()
        riding=(player.on_ground and not player.drop_through.active and player.rect.bottom==old.top
                and player.rect.right>old.left and player.rect.left<old.right)
        page.update(dt)
        if riding:
            player.pos+=pygame.Vector2(page.rect.topleft)-old.topleft
            player.rect.topleft=(round(player.pos.x),round(player.pos.y))
