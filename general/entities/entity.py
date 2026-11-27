"""Clase base de entidades y animador por frames."""

import pygame

import settings as s


class Animator:
    """Recorre una tira horizontal de frames cuadrados (alto = ancho de cada frame).

    Una imagen más alta que ancha (p. ej. el dinosaurio 48x52) es un único frame.
    """

    def __init__(self, strip: pygame.Surface, fps: float = s.FOTOGRAMAS_ANIMACION, loop: bool = True) -> None:
        w, h = strip.get_size()
        size = min(w, h)
        self.frames = [strip.subsurface((i * size, 0, size, h)) for i in range(max(1, w // size))]
        self.fps = fps
        self.loop = loop
        self.time = 0.0

    def reset(self) -> None:
        self.time = 0.0

    def update(self, dt: float) -> None:
        self.time += dt

    @property
    def frame(self) -> pygame.Surface:
        i = int(self.time * self.fps)
        i = i % len(self.frames) if self.loop else min(i, len(self.frames) - 1)
        return self.frames[i]


class Entity:
    """`pos` (float) es la esquina superior izquierda de `rect` (hitbox entera)."""

    def __init__(self, x: float, y: float, w: int, h: int) -> None:
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2()
        self.rect = pygame.Rect(round(x), round(y), w, h)
        self.facing = 1
        self.animator: Animator | None = None
        self.alive = True

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        """Dibuja el frame centrado en X y apoyado en la base de la hitbox."""
        if not self.animator:
            return
        image = self.animator.frame
        if self.facing < 0:
            image = pygame.transform.flip(image, True, False)
        x = self.rect.centerx - image.get_width() // 2 - offset[0]
        y = self.rect.bottom - image.get_height() - offset[1]
        surface.blit(image, (x, y))
