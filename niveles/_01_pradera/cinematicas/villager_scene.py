"""Primer encuentro con Lorem, representado dentro de la Pradera sin avanzar su física."""
from niveles._01_pradera import config as cfg

from math import exp, sin

import pygame

from general.core import save
from general.entities.player import PlayerState
from general.entities.character_art import draw_character
from general.scenes.dialog_scene import CHARS_PER_SECOND, DialogScene
from niveles._01_pradera.arte.pradera_art import PraderaArt
from general.ui.pov_arms import PovArms

INTRO_TIME = cfg.ALDEANO_ESCENA_INTRODUCCION_TIEMPO
OUTRO_TIME = cfg.ALDEANO_ESCENA_DESPEDIDA_TIEMPO
BAR_FRACTION = cfg.ALDEANO_ESCENA_BARRA_FRACCION
PANEL_TOP = cfg.ALDEANO_ESCENA_PANEL_SUPERIOR
FONT_FRACTION = cfg.ALDEANO_ESCENA_FUENTE_FRACCION
GESTURE_RESPONSE = cfg.ALDEANO_ESCENA_GESTO_RESPUESTA
INK = "#101D2A"
CREAM = "#FFF1C1"
GOLD = "#D7B96D"


class VillagerScene(DialogScene):
    transparent = False
    FLAG = "lorem_first_meeting"
    HANDS_SOURCE, LEFT_HAND_SOURCE = PovArms.SOURCES
    SOUNDS = ("lorem_meadow.wav", "lorem_armor.wav")

    def __init__(self, game, level, villager) -> None:
        super().__init__(game, game.assets.dialog("lorem_intro"))
        self.level = level
        self.villager = villager
        self.time = 0.0
        self.outro = None
        self.beat_time = 0.0
        self.gesture = 0.0
        self.channels = []
        self.hands = PovArms(game.assets)
        self.pov_scaled = {}
        self.art = level.pradera_art
        if not self.art:
            self.art = PraderaArt(game.assets, level.tilemap, game.save["character"])
            level.pradera_art = self.art

    def on_enter(self) -> None:
        player = self.level.player
        player.vel.update(0, 0)
        player.state = PlayerState.IDLE
        player.animator = player.animations.get(PlayerState.IDLE)
        player.facing = 1 if self.villager.rect.centerx > player.rect.centerx else -1
        self._play(self.SOUNDS[0], loops=-1)

    def on_exit(self) -> None:
        self.level.player.facing = 1
        for channel in self.channels:
            channel.stop()
        self.channels.clear()

    def _play(self, name: str, loops: int = 0) -> None:
        sound = self.game.assets.sound(f"sounds/{name}") if self.game.audio.enabled else None
        if sound:
            sound.set_volume(self.game.audio.sfx_volume)
            channel = sound.play(loops=loops)
            if channel:
                channel.set_volume(1)
                self.channels.append(channel)

    def _finish(self) -> None:
        flags = self.game.save["flags"]
        if self.FLAG not in flags:
            flags.append(self.FLAG)
            save.write(self.game.save)
        self.game.scenes.pop()

    def update(self, dt: float) -> None:
        dt = max(0, dt)
        self.time += dt
        self.beat_time += dt
        target = float(self.lines[self.index].startswith("Pix:"))
        self.gesture += (target - self.gesture) * (1 - exp(-dt / GESTURE_RESPONSE))
        if self.game.input.pressed("pause"):
            self._finish()
            return
        if not self.game.reduce_effects and self.level.player.animator:
            self.level.player.animator.update(dt)
        if self.outro is not None:
            self.outro += dt
            if self.outro >= OUTRO_TIME:
                self._finish()
            return
        if self.time < INTRO_TIME:
            return
        line = self.lines[self.index]
        self.shown = min(len(line), self.shown + CHARS_PER_SECOND * dt)
        if not (self.game.input.pressed("confirm") or self.game.input.pressed("attack")):
            return
        if self.shown < len(line):
            self.shown = len(line)
        elif self.index + 1 < len(self.lines):
            self.index += 1
            self.shown = 0.0
            self.beat_time = 0.0
            if self.lines[self.index].startswith("Pix:"):
                self._play(self.SOUNDS[1])
        else:
            self.outro = 0.0
            self.level.player.facing = 1

    def _view(self) -> pygame.Rect:
        player, npc = self.level.player.rect, self.villager.rect
        center = (player.centerx + npc.centerx) / 2
        progress = min(1, (self.outro or 0) / OUTRO_TIME)
        progress = 1 if self.game.reduce_effects else progress * progress * (3 - 2 * progress)
        width = 240
        center = (center + 24) * (1 - progress) + player.centerx * progress
        view = pygame.Rect(0, 0, width, round(width * 9 / 16))
        view.center = (round(center), player.bottom - round(view.h * .15))
        view.clamp_ip(pygame.Rect(0, 0, self.level.tilemap.width, self.level.tilemap.height))
        return view

    def _npc_pose(self) -> int:
        if self.outro is not None:
            return 1
        if self.game.reduce_effects:
            return int(self.index == len(self.lines) - 1)
        if self.time < INTRO_TIME:
            return int(self.time > .18)
        return int(self.lines[self.index].startswith("Lorem:") and .18 < self.beat_time < 1.4)

    def draw(self, surface: pygame.Surface) -> None:
        self._draw(surface)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        self._draw(surface)
        return True

    def _draw(self, surface: pygame.Surface) -> None:
        if self.outro is not None:
            self.art.draw(surface, self.level, view=self._view(), cinematic=True, npc_pose=1)
        else:
            self._draw_first_person(surface)
        width, height = surface.get_size()
        bar = round(height * BAR_FRACTION)
        if self.outro is None:
            # Reservar el área de diálogo también durante el saludo oculta los apoyos.
            surface.fill(INK, (0, round(height * PANEL_TOP), width, height))
        surface.fill(INK, (0, 0, width, bar))
        surface.fill(INK, (0, height - bar, width, bar))
        font = self.game.assets.font(None, max(8, round(height * FONT_FRACTION)))
        hint = font.render("Esc / Start: omitir", False, CREAM)
        surface.blit(hint, hint.get_rect(midright=(width - bar, height - bar // 2)))
        if self.time < INTRO_TIME or self.outro is not None:
            return
        panel = pygame.Rect(bar, round(height * PANEL_TOP), width - 2 * bar,
                            height - 2 * bar - round(height * PANEL_TOP))
        surface.fill(INK, panel)
        pygame.draw.rect(surface, GOLD, panel, max(1, width // 720))
        pad = max(4, round(height * .018))
        name, _, full_text = self.lines[self.index].partition(": ")
        name_image = font.render(name.upper(), False, GOLD)
        surface.blit(name_image, (panel.x + pad, panel.y + pad))
        visible = max(0, int(self.shown) - len(name) - 2)
        text_font = self.game.assets.font(None, max(10, round(height * .04)))
        # Ajustar usando el texto completo evita que las palabras salten mientras aparecen.
        rows = [""]
        for word in full_text.split():
            candidate = f"{rows[-1]} {word}".strip()
            if rows[-1] and text_font.size(candidate)[0] > panel.w - 2 * pad:
                rows.append(word)
            else:
                rows[-1] = candidate
        y = panel.y + pad + name_image.get_height() + pad
        for row in rows:
            surface.blit(text_font.render(row[:visible], False, CREAM), (panel.x + pad, y))
            visible = max(0, visible - len(row) - 1)
            y += text_font.get_linesize()
        if self.shown >= len(self.lines[self.index]):
            hint = font.render("Enter / A: seguir", False, GOLD)
            surface.blit(hint, hint.get_rect(bottomright=(panel.right - pad, panel.bottom - pad)))

    def _draw_first_person(self, surface: pygame.Surface) -> None:
        width, height = surface.get_size()
        background = self._pov_background(surface.get_size())
        surface.blit(background, (0, 0))
        breathing = 0 if self.game.reduce_effects else sin(self.time * 2) * height * .002
        frame = self.art.talker_art.npc_frames[self._npc_pose()]
        draw_character(surface, frame, (width * .5, height * 1.04 + breathing),
                       height * .94)
        self._draw_arms(surface)

    def _pov_background(self, size: tuple[int, int]) -> pygame.Surface:
        if size not in self.pov_scaled:
            if len(self.pov_scaled) >= 2:
                self.pov_scaled.clear()
            self.pov_scaled[size] = pygame.transform.scale(self.art.background, size)
        return self.pov_scaled[size]

    def _draw_arms(self, surface: pygame.Surface) -> None:
        gesture = float(self.lines[self.index].startswith("Pix:")) if (
            self.game.reduce_effects
        ) else self.gesture
        self.hands.draw(surface, gesture, self.time, self.game.reduce_effects, bottom=PANEL_TOP)
