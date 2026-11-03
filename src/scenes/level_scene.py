"""Escena genérica de nivel de plataformas: carga un .tmx y mueve a Pix con la cámara."""

import pygame

import settings as s
from src.core.camera import Camera
from src.entities.player import Player
from src.scenes.base_scene import Scene
from src.world.level_loader import find_spawn
from src.world.tilemap import BEHIND_PLAYER, IN_FRONT, Tilemap


class LevelScene(Scene):
    def __init__(self, game, level_id: str) -> None:
        super().__init__(game)
        self.level_id = level_id
        self._load()

    def _load(self) -> None:
        self.tilemap = Tilemap.from_tmx(s.MAPS_DIR / f"{self.level_id}.tmx")
        self.player = Player(find_spawn(self.tilemap), self.game.assets)
        self.camera = Camera(self.tilemap.width, self.tilemap.height)
        self.camera.update(self.player.rect, 0, snap=True)

    def update(self, dt: float) -> None:
        if self.game.input.pressed("pause"):
            # shortcut: vuelve al menú hasta que exista PauseScene (fase 3)
            self.game.scenes.pop()
            return
        self.player.update(dt, self.game.input, self.tilemap)
        self.camera.update(self.player.rect, dt)

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_SKY)
        offset = self.camera.offset
        self.tilemap.draw(surface, offset, BEHIND_PLAYER)
        self.player.draw(surface, offset)
        self.tilemap.draw(surface, offset, IN_FRONT)
        if self.game.debug["show_hitboxes"]:
            hitbox = self.player.rect.move(-offset[0], -offset[1])
            pygame.draw.rect(surface, s.COLOR_GLITCH_GREEN, hitbox, 1)

    def debug_reload(self) -> None:
        self._load()
