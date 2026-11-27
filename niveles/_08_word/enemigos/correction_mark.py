"""Marca roja disparada por el Autocorrector; se puede destruir con la espada."""
from niveles._08_word import config as cfg
import pygame
from general.entities.enemies.enemy import Enemy
from general.core.timer import Timer

class CorrectionMark(Enemy):
    DAMAGE = cfg.CORRECCION_MARCA_DANO
    SIZE = cfg.CORRECCION_MARCA_TAMANO
    SPEED = cfg.CORRECCION_MARCA_VELOCIDAD
    LIFE = cfg.CORRECCION_MARCA_PERSISTENCIA

    def __init__(self, center, direction) -> None:
        super().__init__(center[0] - 4, center[1] - 3, {})
        self.vel = pygame.Vector2(direction) * self.SPEED
        self.life = Timer(self.LIFE)
        self.life.start()

    def update(self, dt: float, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        self.life.update(dt)
        self.pos += self.vel * dt
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        if not self.life.active or tilemap.solids_in(self.rect):
            self.alive = False

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        box = self.rect.move(-offset[0], -offset[1])
        pygame.draw.lines(surface, '#A63D52', False, [(box.left, box.centery), (box.left + 2, box.top), (box.left + 5, box.bottom - 1), (box.right - 1, box.centery)], 2)
