"""Nivel Sin Conexión: auto-scroll de 90 s, ruptura con Clip y jefe Dinosaurio de Chrome.

1. Pix corre solo cada vez más rápido (100 → 160 px/s); el jugador salta y hace dash.
2. Un muro de cactus glitch al final: el aviso "Usa tu glitch" y Clip para pasar detiene el
   auto-scroll. 3. Arena del Dinosaurio: 3 antenas → "Conexión restablecida" → escritorio.
"""
from niveles._07_chrome import config as cfg

import math

import pygame

import settings as s
from general.core import save
from general.scenes.dialog_scene import DialogScene
from general.scenes.level_scene import LevelScene

NO_CONNECTION_FONT = cfg.ESCENA_SIN_CONEXION_FUENTE
BG_DINO_SCALE = cfg.ESCENA_FONDO_DINOSAURIO_ESCALA
BG_DINO_X = cfg.ESCENA_FONDO_DINOSAURIO_X


class OfflineScene(LevelScene):
    BOSS_MUSIC = cfg.SIN_CONEXION_ESCENA_JEFE_MUSICA
    ATTACK_SOUNDS = {'warn': 'offline_warn.wav', 'charge': 'offline_charge.wav',
                     'jump': 'offline_charge.wav', 'roar': 'offline_roar.wav'}
    def __init__(self, game, level_id: str = "offline") -> None:
        self.big_font = game.assets.font(None, NO_CONNECTION_FONT)
        dino = game.assets.image("sprites/dino.png")
        self.bg_dino = pygame.transform.scale_by(dino, BG_DINO_SCALE)
        super().__init__(game, level_id)

    def _load(self) -> None:
        super()._load()
        self.offline_art = None
        self.run_time = 0.0
        self.autoscroll = True
        self.ending = False
        self.player.auto_run_speed = cfg.SIN_CONEXION_DESPLAZAMIENTO_VELOCIDAD[0]

    def update(self, dt: float) -> None:
        if self.ending:
            return
        if self.autoscroll:
            self.run_time += dt
            lo, hi = cfg.SIN_CONEXION_DESPLAZAMIENTO_VELOCIDAD
            t = min(self.run_time / cfg.SIN_CONEXION_AVANCE_AUTOMATICO_TIEMPO, 1.0)
            self.player.auto_run_speed = lo + (hi - lo) * t
        before = {boss: boss.state for boss in self.bosses}
        super().update(dt)
        for boss in self.bosses:
            sound = self.ATTACK_SOUNDS.get(boss.state)
            if boss.active and sound and boss.state != before.get(boss):
                self.game.audio.play_sfx(sound)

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
        enemy.alive=False
        self._show_banner("Conexión restablecida")
        self.ending = True
        if "offline_done" not in self.game.save["flags"]:
            self.game.save["flags"].append("offline_done")
        self.game.save['level']='desktop'
        save.write(self.game.save)
        from niveles._07_chrome.cinematicas.offline_ending_scene import OfflineEndingScene
        self.game.scenes.push(OfflineEndingScene(self.game,self,enemy))

    def _draw_background(self, surface: pygame.Surface) -> None:
        super()._draw_background(surface)
        text = self.big_font.render("No hay conexión a internet", False, (0x9A, 0x9A, 0x9A))
        surface.blit(text, text.get_rect(center=(surface.get_width() // 2, 70)))
        if self.autoscroll:
            # el dinosaurio corre detrás, en el fondo, sin saber que Pix está en su juego
            ground = 14 * s.TAMANO_BALDOSA - self.camera.offset[1]
            bob = abs(math.sin(self.time * 10)) * 3
            surface.blit(self.bg_dino, self.bg_dino.get_rect(bottomleft=(BG_DINO_X, ground - bob)))

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        if self.offline_art is None:
            from niveles._07_chrome.arte.offline_art import OfflineArt
            try:
                self.offline_art = OfflineArt(self.game.assets, self.game.save['character'], self.tilemap)
            except (OSError, ValueError, pygame.error):
                self.offline_art = False
        if self.offline_art is False:
            return False
        self.offline_art.draw(surface, self)
        self.last_frame = pygame.transform.scale(surface, (s.ANCHO_INTERNO, s.ALTO_INTERNO))
        return True

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        if self.ending:
            text = self.banner_font.render("Esc / Start: omitir", False, (255, 255, 255))
            box = text.get_rect(bottomright=(surface.get_width() - 6, surface.get_height() - 6)).inflate(6, 4)
            surface.fill(s.COLOR_CONTORNO, box)
            surface.blit(text, text.get_rect(center=box.center))
