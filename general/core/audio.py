"""Música y efectos con volumen global. Ignora archivos faltantes y la falta de audio."""
import settings as s
from pathlib import Path
from general.core.resources import resource_path

import logging

import pygame

from general.core.assets import Assets

log = logging.getLogger(__name__)

VOLUMEN_MUSICA = s.VOLUMEN_MUSICA
VOLUMEN_EFECTOS = s.VOLUMEN_EFECTOS
ATERRIZAJE_MINIMO_VELOCIDAD = s.ATERRIZAJE_MINIMO_VELOCIDAD


class Audio:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.music_volume = VOLUMEN_MUSICA
        self.sfx_volume = VOLUMEN_EFECTOS
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error:
                log.warning("Sin dispositivo de audio; el juego sigue en silencio")
        self.enabled = bool(pygame.mixer.get_init())
        self.current_music: str | None = None

    def play_music(self, name: str, loop: bool = True) -> None:
        """`name` es relativo a general/recursos/music/."""
        if not self.enabled or name == self.current_music:
            return
        path = resource_path(Path('music') / name, self.assets.root)
        if not path.exists():
            log.info("Música no encontrada: %s", name)
            return
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(self.music_volume)
        pygame.mixer.music.play(-1 if loop else 0)
        self.current_music = name

    def stop_music(self, fade_ms: int = 0) -> None:
        if self.enabled:
            if fade_ms > 0:
                if self.current_music:
                    pygame.mixer.music.fadeout(fade_ms)
            else:
                pygame.mixer.music.stop()
        self.current_music = None

    def play_sfx(self, name: str) -> None:
        """`name` es relativo a general/recursos/sounds/."""
        sound = self.assets.sound(f"sounds/{name}") if self.enabled else None
        if sound:
            sound.set_volume(self.sfx_volume)
            sound.play()

    def set_focus(self, focused: bool) -> None:
        """Suspende o reanuda canales y música sin cambiar pista ni volumen."""
        if not self.enabled:
            return
        if focused:
            pygame.mixer.unpause()
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.pause()
            pygame.mixer.music.pause()

    def movement_feedback(self, player, was_grounded: bool, fall_speed: float) -> None:
        """Señales de acciones aceptadas por la física, una vez por actualización."""
        if player.dead:
            return
        if player.jumped_this_frame:
            self.play_sfx('jump.wav')
        if player.dashed_this_frame:
            self.play_sfx('dash.wav')
        if not was_grounded and player.on_ground and fall_speed > ATERRIZAJE_MINIMO_VELOCIDAD:
            self.play_sfx('land.wav')
