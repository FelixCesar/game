"""Subrayado de revisión: aviso, golpe y descanso, sin contacto durante el aviso."""
from niveles._08_word import config as cfg
import pygame
from general.entities.enemies.enemy import Enemy


class CorrectionStamp(Enemy):
    DAMAGE = cfg.CORRECCION_SELLO_DANO
    INVULNERABLE = cfg.CORRECCION_SELLO_INVULNERABLE
    WARNING = cfg.CORRECCION_SELLO_ADVERTENCIA
    ACTIVE = cfg.CORRECCION_SELLO_ACTIVO
    REST = cfg.CORRECCION_SELLO_DESCANSO

    def __init__(self, x, y, props, assets=None):
        super().__init__(x, y, props, assets)
        self.area = pygame.Rect(x, y, 56, 10)
        # Solo attack_rect causa daño; el aviso nunca concede invulnerabilidad a Pix.
        self.rect.size = (0, 0)
        self.time = 0.0
        self.once = props.get('once', False)

    @property
    def state(self):
        phase = self.time % (self.WARNING + self.ACTIVE + self.REST)
        return 'warn' if phase < self.WARNING else 'active' if phase < self.WARNING + self.ACTIVE else 'rest'

    def update(self, dt, player, tilemap):
        self.time += max(0, dt)
        if self.once and self.time >= self.WARNING + self.ACTIVE:
            self.alive = False

    def attack_rect(self):
        return self.area if self.alive and self.state == 'active' else None

    def can_be_hit(self, player):
        return False

    def draw(self, surface, offset):
        if self.state == 'rest':
            return
        box = self.area.move(-offset[0], -offset[1])
        if self.state == 'warn':
            pygame.draw.rect(surface, '#A63D52', box, 1)
            for x in range(box.left + 2, box.right - 2, 7):
                pygame.draw.line(surface, '#A63D52', (x, box.bottom - 2), (x + 3, box.top + 2))
        else:
            surface.fill('#A63D52', box)
            pygame.draw.line(surface, '#FFF1CC', (box.left, box.centery), (box.right - 1, box.centery), 2)
