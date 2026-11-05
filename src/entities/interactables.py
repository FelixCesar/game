"""Objetos del mapa con los que Pix interactúa: checkpoints, triggers, carteles y salidas."""

import pygame

import settings as s
from src.core.assets import Assets
from src.entities.entity import Animator, Entity


class Checkpoint(Entity):
    """Al tocarlo guarda la posición y rellena la vida (lo resuelve LevelScene)."""

    def __init__(self, x: float, y: float, assets: Assets | None = None) -> None:
        super().__init__(x, y, s.TILE_SIZE, s.TILE_SIZE)
        self.active = False
        if assets:
            self.animator = Animator(assets.image("sprites/checkpoint.png"))

    @property
    def respawn_point(self) -> tuple[float, float]:
        """Esquina superior izquierda de la hitbox de Pix apoyada en la base del disquete."""
        w, h = s.PLAYER_HITBOX
        return float(self.rect.centerx - w // 2), float(self.rect.bottom - h)

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        super().draw(surface, offset)
        if self.active:
            box = self.rect.move(-offset[0], -offset[1])
            pygame.draw.rect(surface, s.COLOR_GLITCH_GREEN, box, 1)


class Trigger:
    """Zona invisible que dispara `event` una sola vez cuando Pix entra."""

    def __init__(self, rect: pygame.Rect, event: str) -> None:
        self.rect = rect
        self.event = event
        self.fired = False


class Sign(Entity):
    """Cartel con texto de desarrollador; se lee con ↑ estando cerca."""

    def __init__(self, x: float, y: float, dialog_id: str, assets: Assets | None = None) -> None:
        super().__init__(x, y, s.TILE_SIZE, s.TILE_SIZE)
        self.dialog_id = dialog_id
        if assets:
            self.animator = Animator(assets.image("sprites/sign.png"))


class Exit:
    """Salida a `target` (id de nivel o escena). No funciona mientras quede un jefe vivo."""

    def __init__(self, rect: pygame.Rect, target: str) -> None:
        self.rect = rect
        self.target = target


class LetterKey(Entity):
    """Letra del reto "GUARDAR": se golpea con la espada en el orden `order`."""

    SIZE = (12, 14)

    def __init__(self, x: float, y: float, letter: str, order: int, font: pygame.font.Font | None):
        super().__init__(x, y, *self.SIZE)
        self.letter = letter
        self.order = order
        self.lit = False
        self.font = font

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        box = self.rect.move(-offset[0], -offset[1])
        surface.fill(s.COLOR_GLITCH_GREEN if self.lit else s.COLOR_WINDOW, box)
        pygame.draw.rect(surface, s.COLOR_TEXT, box, 1)
        if self.font:
            text = self.font.render(self.letter, False, s.COLOR_TEXT)
            surface.blit(text, text.get_rect(center=box.center))


class Antenna(Entity):
    """Antena wifi del jefe Dinosaurio: aparece en orden y se activa con 3 golpes."""

    def __init__(self, x: float, y: float, order: int) -> None:
        super().__init__(x, y, *s.ANTENNA_SIZE)
        self.order = order
        self.hits = 0

    @property
    def active(self) -> bool:
        return self.hits >= s.ANTENNA_HITS

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        box = self.rect.move(-offset[0], -offset[1])
        color = s.COLOR_GLITCH_GREEN if self.active else s.COLOR_DINO
        surface.fill(color, (box.centerx - 1, box.y + 6, 3, box.h - 6))  # mástil
        surface.fill(color, (box.x, box.bottom - 3, box.w, 3))  # base
        for i in range(self.hits + 1):  # ondas: una más por golpe
            r = 3 + 3 * i
            wave = pygame.Rect(box.centerx - r, box.y + 6 - r, 2 * r, 2 * r)
            pygame.draw.arc(surface, color, wave, 0.5, 2.6)


class Chaser:
    """Cursor de texto: una línea que sube desde abajo borrando plataformas. Invencible."""

    def __init__(self, y: float, speed: float, stop_y: float) -> None:
        self.y = y
        self.start_y = y
        self.speed = speed
        self.stop_y = stop_y
        self.active = False

    def update(self, dt: float) -> None:
        if self.active:
            self.y = max(self.stop_y, self.y - self.speed * dt)
            if self.y == self.stop_y:
                self.active = False
