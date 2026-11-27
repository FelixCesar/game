"""Pila de escenas: solo la de arriba recibe input y se actualiza."""

import pygame

from general.scenes.base_scene import Scene


class SceneManager:
    def __init__(self) -> None:
        self._stack: list[Scene] = []

    @property
    def top(self) -> Scene | None:
        return self._stack[-1] if self._stack else None

    @property
    def empty(self) -> bool:
        return not self._stack

    def push(self, scene: Scene) -> None:
        self._stack.append(scene)
        scene.on_enter()

    def pop(self) -> Scene:
        scene = self._stack.pop()
        scene.on_exit()
        return scene

    def replace(self, scene: Scene) -> None:
        if self._stack:
            self.pop()
        self.push(scene)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.top:
            self.top.handle_event(event)

    def update(self, dt: float) -> None:
        if self.top:
            self.top.update(dt)

    def draw(
        self, surface: pygame.Surface, presentation: pygame.Surface | None = None
    ) -> None:
        """Dibuja desde la primera escena opaca bajo las transparentes hasta la de arriba."""
        start = len(self._stack) - 1
        while start > 0 and self._stack[start].transparent:
            start -= 1
        for scene in self._stack[max(start, 0) :]:
            if presentation is not None and scene.transparent:
                overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
                scene.draw(overlay)
                surface.blit(overlay, (0, 0))
                presentation.blit(pygame.transform.scale(overlay, presentation.get_size()), (0, 0))
            else:
                scene.draw(surface)
                if presentation is not None and not scene.draw_presentation(presentation):
                    pygame.transform.scale(surface, presentation.get_size(), presentation)
