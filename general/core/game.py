"""Bucle principal: ventana, superficie interna 480x270, escalado entero y reloj."""

import pygame

import settings as s
from general.core import save
from general.core.assets import Assets
from general.core.audio import Audio
from general.core.input import Input
from general.core.scene_manager import SceneManager

DEBUG_FONT_SIZE = 12


class Game:
    def __init__(self) -> None:
        from general.core.configuration import require_valid_settings
        require_valid_settings()
        pygame.init()
        pygame.display.set_caption(s.TITULO)
        if s.PANTALLA_COMPLETA:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            size = (s.ANCHO_INTERNO * s.ESCALA_INICIAL, s.ALTO_INTERNO * s.ESCALA_INICIAL)
            self.window = pygame.display.set_mode(size)
        self.surface = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO))
        self.presentation = pygame.Surface(self._presentation_size())
        self.clock = pygame.time.Clock()
        self.input = Input()
        self.assets = Assets()
        self.audio = Audio(self.assets)
        self.scenes = SceneManager()
        self.save = save.load()
        for key in ("music_volume", "sfx_volume"):
            value = self.save["options"].get(key, save.DEFAULTS["options"][key])
            if not isinstance(value, (int, float)) or not 0 <= value <= 1:
                value = save.DEFAULTS["options"][key]
            setattr(self.audio, key, value)
        # F1: hitboxes y FOTOGRAMAS_SEGUNDO; F3: vida infinita (las escenas leen estos valores)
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
        dt = min(self.clock.tick(s.FOTOGRAMAS_SEGUNDO) / 1000, s.PASO_TIEMPO_MAXIMO)
        events = pygame.event.get()
        was_focused = self.input.focused
        self.input.update(events)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and s.DEPURACION and self.input.focused:
                self._debug_key(event.key)
            if self.input.focused:
                self.scenes.handle_event(event)
        if not self.running:
            return
        if was_focused != self.input.focused:
            self.audio.set_focus(self.input.focused)
        if not self.input.focused:
            return
        self.scenes.update(dt)
        if not self.running or self.scenes.empty:
            return
        if self.presentation.get_size() != self._presentation_size():
            self.presentation = pygame.Surface(self._presentation_size())
        self.scenes.draw(self.surface, self.presentation)
        if self.debug["show_hitboxes"]:
            fps = self.assets.font(None, DEBUG_FONT_SIZE).render(
                f"{self.clock.get_fps():.0f} FOTOGRAMAS_SEGUNDO", False, s.COLOR_FALLO_VERDE
            )
            self.surface.blit(fps, (2, s.ALTO_INTERNO - fps.get_height() - 2))
            scale = self.presentation.get_width() // s.ANCHO_INTERNO
            self.presentation.blit(
                pygame.transform.scale(fps, (fps.get_width() * scale, fps.get_height() * scale)),
                (2 * scale, self.presentation.get_height() - (fps.get_height() + 2) * scale),
            )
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

    def _presentation_size(self) -> tuple[int, int]:
        ww, wh = self.window.get_size()
        k = max(1, min(ww // s.ANCHO_INTERNO, wh // s.ALTO_INTERNO))
        return s.ANCHO_INTERNO * k, s.ALTO_INTERNO * k

    def _present(self) -> None:
        """Escala la superficie interna por el mayor entero que quepa, centrada (sin suavizado)."""
        ww, wh = self.window.get_size()
        size = self.presentation.get_size()
        self.window.fill((0, 0, 0))
        self.window.blit(
            self.presentation, ((ww - size[0]) // 2, (wh - size[1]) // 2)
        )
        pygame.display.flip()
