"""Bucle principal: ventana, superficie interna 480x270, escalado entero y reloj."""

import pygame

import settings as s
from src.core import save
from src.core.assets import Assets
from src.core.audio import Audio
from src.core.input import Input
from src.core.scene_manager import SceneManager

DEBUG_FONT_SIZE = 12


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(s.TITLE)
        if s.FULLSCREEN:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            size = (s.INTERNAL_WIDTH * s.DEFAULT_SCALE, s.INTERNAL_HEIGHT * s.DEFAULT_SCALE)
            self.window = pygame.display.set_mode(size)
        self.surface = pygame.Surface((s.INTERNAL_WIDTH, s.INTERNAL_HEIGHT))
        self.clock = pygame.time.Clock()
        self.input = Input()
        self.assets = Assets()
        self.audio = Audio(self.assets)
        self.scenes = SceneManager()
        self.save = save.load()
        # F1: hitboxes y FPS; F3: vida infinita (las escenas leen estos valores)
        self.debug = {"show_hitboxes": False, "infinite_life": False}
        self.running = True

    def option(self, key: str) -> bool:
        """Opción del jugador; las que no estén en un guardado antiguo usan el valor por defecto."""
        return self.save["options"].get(key, save.DEFAULTS["options"][key])

    @property
    def reduce_effects(self) -> bool:
        return self.option("reduce_effects")

    def run(self) -> None:
        while self.running and not self.scenes.empty:
            self.tick()
        pygame.quit()

    def quit(self) -> None:
        self.running = False

    def tick(self) -> None:
        """Un frame: input → eventos → update → draw → escalar → flip."""
        dt = min(self.clock.tick(s.FPS) / 1000, s.MAX_DT)
        events = pygame.event.get()
        self.input.update(events)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and s.DEBUG:
                self._debug_key(event.key)
            self.scenes.handle_event(event)
        self.scenes.update(dt)
        if not self.running or self.scenes.empty:
            return
        self.scenes.draw(self.surface)
        if self.debug["show_hitboxes"]:
            fps = self.assets.font(None, DEBUG_FONT_SIZE).render(
                f"{self.clock.get_fps():.0f} FPS", False, s.COLOR_GLITCH_GREEN
            )
            self.surface.blit(fps, (2, s.INTERNAL_HEIGHT - fps.get_height() - 2))
        self._present()

    def _debug_key(self, key: int) -> None:
        if key == pygame.K_F1:
            self.debug["show_hitboxes"] = not self.debug["show_hitboxes"]
        elif key == pygame.K_F3:
            self.debug["infinite_life"] = not self.debug["infinite_life"]
        elif key == pygame.K_F2 and self.scenes.top:
            self.scenes.top.debug_next_level()
        elif key == pygame.K_F5 and self.scenes.top:
            self.scenes.top.debug_reload()

    def _present(self) -> None:
        """Escala la superficie interna por el mayor entero que quepa, centrada (sin suavizado)."""
        ww, wh = self.window.get_size()
        k = max(1, min(ww // s.INTERNAL_WIDTH, wh // s.INTERNAL_HEIGHT))
        size = (s.INTERNAL_WIDTH * k, s.INTERNAL_HEIGHT * k)
        self.window.fill((0, 0, 0))
        self.window.blit(
            pygame.transform.scale(self.surface, size), ((ww - size[0]) // 2, (wh - size[1]) // 2)
        )
        pygame.display.flip()
