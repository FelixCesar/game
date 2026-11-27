"""El Autocorrector solo pierde control al recibir una errata del puzzle."""
from niveles._08_word import config as cfg
import pygame
from general.entities.bosses.boss_base import BossBase
from niveles._08_word.enemigos.correction_mark import CorrectionMark
from general.core.timer import Timer
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp

class Autocorrector(BossBase):
    DAMAGE = cfg.AUTOCORRECTOR_DANO
    NAME = cfg.AUTOCORRECTOR_NOMBRE
    SIZE = cfg.AUTOCORRECTOR_TAMANO
    HP = cfg.AUTOCORRECTOR_VIDA
    INVULNERABLE = cfg.AUTOCORRECTOR_INVULNERABLE
    IDLE = cfg.AUTOCORRECTOR_REPOSO
    WARNING = cfg.AUTOCORRECTOR_ADVERTENCIA
    CAST = cfg.AUTOCORRECTOR_LANZAMIENTO
    STAGGER = cfg.AUTOCORRECTOR_TAMBALEO
    REVIEW = cfg.AUTOCORRECTOR_REVISION
    OPTIONS = cfg.AUTOCORRECTOR_OPCIONES
    TYPOS = cfg.AUTOCORRECTOR_ERRATAS

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.state = 'idle'
        self.timer = Timer(self.IDLE)
        self.timer.start()

    @property
    def round(self) -> int:
        return min(len(self.OPTIONS) - 1, self.max_hp - self.hp)

    @property
    def typo_index(self) -> int:
        return self.TYPOS[self.round]

    @property
    def phase(self) -> int:
        return 3 if self.hp <= 2 else 2 if self.hp <= 3 else 1

    def can_be_hit(self, player) -> bool:
        return False

    @property
    def can_answer(self) -> bool:
        return self.active and self.alive and self.state == 'review'

    def submit_typo(self) -> None:
        if not self.can_answer:
            return
        self.hp -= 1
        self.flash.start()
        if self.hp <= 0:
            self.alive = False
        self.state = 'stagger'
        self.timer.start(self.STAGGER)

    def reject_word(self) -> None:
        self.state = 'warn'
        self.timer.start(self.WARNING)

    def update(self, dt: float, player, tilemap) -> None:
        super().update(dt, player, tilemap)
        if not self.active or not self.alive:
            return
        self.facing = -1 if player.rect.centerx < self.rect.centerx else 1
        self.timer.update(dt)
        if self.timer.active:
            return
        if self.state in ('idle', 'stagger'):
            self.state = 'warn'
            self.timer.start(self.WARNING if self.phase == 1 else self.WARNING * 0.75)
        elif self.state == 'warn':
            origin = (self.rect.left - 4 if self.facing < 0 else self.rect.right + 4, self.rect.centery)
            direction = pygame.Vector2(player.rect.center) - origin
            if not direction.length_squared():
                direction = pygame.Vector2(-1, 0)
            direction = direction.normalize()
            for angle in ((-24, -12, 0, 12, 24) if self.phase == 3 else (-12, 0, 12)):
                self.spawned.append(CorrectionMark(origin, direction.rotate(angle)))
            if self.phase >= 2:
                self.spawned.append(CorrectionStamp(player.rect.centerx - 28, 214, {'once': True}))
            self.state = 'cast'
            self.timer.start(self.CAST)
        elif self.state == 'cast':
            self.state = 'review'
            self.timer.start(self.REVIEW)
        else:
            self.state = 'warn'
            self.timer.start(self.WARNING)

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        rect = self.rect.move(-offset[0], -offset[1])
        surface.fill('#DCE5F2', rect)
        pygame.draw.rect(surface, '#185ABD', rect, 2)
        pygame.draw.line(surface, '#A63D52', (rect.left + 5, rect.centery), (rect.right - 5, rect.centery), 3)
