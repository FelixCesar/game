"""Nivel Sin Conexión: auto-scroll de 60 s, ruptura con Clip y jefe Dinosaurio de Chrome.

1. Pix corre solo cada vez más rápido (100 → 160 px/s); el jugador salta y hace dash.
2. Un muro de cactus glitch al final: el aviso "Usa tu glitch" y Clip para pasar detiene el
   auto-scroll. 3. Arena del Dinosaurio: 3 antenas → "Conexión restablecida" → créditos.
"""

import math

import pygame

import settings as s
from src.core import save
from src.core.timer import Timer
from src.scenes.dialog_scene import DialogScene
from src.scenes.level_scene import BOSS_PARTICLES, LevelScene

NO_CONNECTION_FONT = 20
GRAY_PARTICLES = (s.COLOR_DINO, (0x9A, 0x9A, 0x9A), s.COLOR_TEXT)
BG_DINO_SCALE = 0.5
BG_DINO_X = 12


class OfflineScene(LevelScene):
    def __init__(self, game, level_id: str = "offline") -> None:
        self.big_font = game.assets.font(None, NO_CONNECTION_FONT)
        dino = game.assets.image("sprites/dino.png")
        self.bg_dino = pygame.transform.scale_by(dino, BG_DINO_SCALE)
        super().__init__(game, level_id)

    def _load(self) -> None:
        super()._load()
        self.run_time = 0.0
        self.autoscroll = True
        self.ending = False
        self.credits_timer = Timer(s.BOSS_BANNER_TIME)
        self.player.auto_run_speed = s.OFFLINE_SCROLL_SPEED[0]

    def update(self, dt: float) -> None:
        if self.autoscroll:
            self.run_time += dt
            lo, hi = s.OFFLINE_SCROLL_SPEED
            t = min(self.run_time / s.OFFLINE_AUTOSCROLL_TIME, 1.0)
            self.player.auto_run_speed = lo + (hi - lo) * t
        super().update(dt)
        if self.ending:
            self.credits_timer.update(dt)
            if not self.credits_timer.active:
                self._go("credits")

    def _fire(self, event: str) -> None:
        if event == "glitch_hint":
            self._show_banner("¡Usa tu glitch!  [C]")
        elif event == "stop_autoscroll":
            self.autoscroll = False
            self.player.auto_run_speed = None
            self.game.scenes.push(DialogScene(self.game, self.game.assets.dialog("antennas_hint")))
        else:
            super()._fire(event)

    def _on_enemy_killed(self, enemy) -> None:
        if enemy not in self.bosses:
            super()._on_enemy_killed(enemy)
            return
        # el dinosaurio se desintegra en píxeles y la página carga
        self.bosses.remove(enemy)
        self.particles.emit(enemy.rect.center, BOSS_PARTICLES * 2, GRAY_PARTICLES, speed=160)
        self._show_banner("Conexión restablecida")
        self.ending = True
        self.credits_timer.start()
        if "offline_done" not in self.game.save["flags"]:
            self.game.save["flags"].append("offline_done")
        save.write(self.game.save)

    def _draw_background(self, surface: pygame.Surface) -> None:
        super()._draw_background(surface)
        text = self.big_font.render("No hay conexión a internet", False, (0x9A, 0x9A, 0x9A))
        surface.blit(text, text.get_rect(center=(surface.get_width() // 2, 70)))
        if self.autoscroll:
            # el dinosaurio corre detrás, en el fondo, sin saber que Pix está en su juego
            ground = 14 * s.TILE_SIZE - self.camera.offset[1]
            bob = abs(math.sin(self.time * 10)) * 3
            surface.blit(self.bg_dino, self.bg_dino.get_rect(bottomleft=(BG_DINO_X, ground - bob)))
