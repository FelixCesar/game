"""Base de los jefes: nombre, fases, barra de vida arriba y activación al entrar en la arena."""

import pygame

import settings as s
from general.entities.enemies.enemy import Enemy

BAR_SIZE = (160, 5)
BAR_TOP = 18


class BossBase(Enemy):
    NAME = ""

    def __init__(self, x, y, props, assets=None) -> None:
        super().__init__(x, y, props, assets)
        self.max_hp = self.HP
        self.active = False  # la escena lo activa cuando Pix entra en la arena
        self.intro_dialog = props.get("dialog_id")

    @property
    def phase(self) -> int:
        return 1

    def activate(self) -> None:
        self.active = True

    def draw_bar(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        bar = pygame.Rect((0, 0), BAR_SIZE)
        bar.midtop = (surface.get_width() // 2, BAR_TOP)
        name = font.render(self.NAME, False, (255, 255, 255))
        surface.blit(name, name.get_rect(midbottom=(bar.centerx, bar.top - 1)))
        surface.fill(s.COLOR_CONTORNO, bar)
        fill = bar.copy()
        fill.w = round(bar.w * max(self.hp, 0) / self.max_hp)
        surface.fill(s.COLOR_PIX_CAPA, fill)
        pygame.draw.rect(surface, (255, 255, 255), bar, 1)
