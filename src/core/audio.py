"""Música y efectos con volumen global. Ignora archivos faltantes y la falta de audio."""

import logging

import pygame

from src.core.assets import Assets

log = logging.getLogger(__name__)

MUSIC_VOLUME = 0.7
SFX_VOLUME = 0.8


class Audio:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.music_volume = MUSIC_VOLUME
        self.sfx_volume = SFX_VOLUME
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error:
                log.warning("Sin dispositivo de audio; el juego sigue en silencio")
        self.enabled = bool(pygame.mixer.get_init())
        self.current_music: str | None = None

    def play_music(self, name: str, loop: bool = True) -> None:
        """`name` es relativo a assets/music/."""
        if not self.enabled or name == self.current_music:
            return
        path = self.assets.root / "music" / name
        if not path.exists():
            log.info("Música no encontrada: %s", name)
            return
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(self.music_volume)
        pygame.mixer.music.play(-1 if loop else 0)
        self.current_music = name

    def stop_music(self) -> None:
        if self.enabled:
            pygame.mixer.music.stop()
        self.current_music = None

    def play_sfx(self, name: str) -> None:
        """`name` es relativo a assets/sounds/."""
        sound = self.assets.sound(f"sounds/{name}") if self.enabled else None
        if sound:
            sound.set_volume(self.sfx_volume)
            sound.play()
