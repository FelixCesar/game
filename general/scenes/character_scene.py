"""Elección de protagonista, con protección de la partida anterior."""

import copy
import logging
from math import pi, sin

import pygame

import settings as s
from general.core import save
from general.entities.character_art import animation_frames, draw_character
from general.scenes.base_scene import Scene
from general.scenes.loading_scene import LoadingScene
from general.ui.menus import Menu
from general.ui.loading_art import LoadingArt


log = logging.getLogger(__name__)
LABELS = ("Hombre", "Mujer")
PREVIEW_CYCLE = s.PERSONAJE_ESCENA_VISTA_PREVIA_CICLO
ENTRY_TIME = s.PERSONAJE_ESCENA_ENTRADA_TIEMPO


class CharacterScene(Scene):
    def __init__(self, game, replace_existing: bool = False) -> None:
        super().__init__(game)
        self.menu = Menu(LABELS, game.assets.font(None, 20))
        self.menu.index = save.CHARACTERS.index(game.save["character"])
        self.confirm_menu = Menu(("Cancelar", "Reemplazar"), game.assets.font(None, 20))
        self.replace_existing = replace_existing
        self.confirming = False
        self.time = 0.0
        self.preview_time = 0.0
        self.entry_time = 0.0
        self.error = ""
        self.previews = {}
        self.art = LoadingArt(game.assets)
        self.backdrop = game.assets.image(LoadingArt.BACKGROUND)
        if min(self.backdrop.get_size()) <= 100:
            self.backdrop = None
        for name in save.CHARACTERS:
            try:
                self.previews[name] = {
                    state: animation_frames(game.assets, name, state)
                    for state in ("idle", "run", "jump", "attack")
                }
            except (OSError, ValueError, pygame.error) as error:
                log.warning("Preview de %s no disponible: %s", name, error)
                self.error = "Falta la vista de un personaje."

    def on_enter(self) -> None:
        self.game.audio.play_music("title.wav")

    def update(self, dt: float) -> None:
        if not self.game.reduce_effects:
            self.time += dt
            if not self.confirming:
                self.preview_time += max(0, dt)
                self.entry_time += max(0, dt)
        inp = self.game.input
        if inp.pressed("pause"):
            self.game.audio.play_sfx("ui_back.wav")
            if self.confirming:
                self.confirming = False
            else:
                self.game.scenes.pop()
            return
        if self.confirming:
            choice = self.confirm_menu.update(inp)
            if choice:
                self.game.audio.play_sfx("ui_back.wav" if choice == "Cancelar" else "ui_confirm.wav")
            if choice == "Cancelar":
                self.confirming = False
            elif choice == "Reemplazar":
                self._start()
            return
        previous = self.menu.index
        if inp.pressed("left") or inp.pressed("right"):
            self.menu.index = 1 - self.menu.index
        choice = self.menu.update(inp)
        if previous != self.menu.index:
            self.preview_time = self.entry_time = 0.0
            self.game.audio.play_sfx("ui_move.wav")
        if choice:
            self.game.audio.play_sfx("ui_confirm.wav")
            if self.replace_existing:
                self.confirm_menu.index = 0
                self.confirming = True
            else:
                self._start()

    def _start(self) -> None:
        """Entrega el candidato a carga; aún no sustituye el progreso anterior."""
        previous = self.game.save
        candidate = copy.deepcopy(save.DEFAULTS)
        candidate["options"] = copy.deepcopy(previous["options"])
        candidate["character"] = save.CHARACTERS[self.menu.index]
        candidate["started"] = True
        self.game.scenes.push(LoadingScene(self.game, s.ORDEN_NIVELES[0], candidate))

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_presentation(surface)

    def _preview_pose(self) -> tuple[str, int, float, str]:
        time = 0 if self.game.reduce_effects else self.preview_time % PREVIEW_CYCLE
        if 2 <= time < 3.6:
            return 'run', int((time - 2) * s.FOTOGRAMAS_ANIMACION) % 6, 0, 'CAMINAR'
        if 4 <= time < 5:
            progress = time - 4
            return 'jump', int(progress >= .5), sin(progress * pi) * 8, 'SALTO'
        if 5 <= time < 5.65:
            return 'attack', min(3, int((time - 5) / .65 * 4)), 0, 'ESPADA'
        return 'idle', int(time * s.REPOSO_ANIMACION_FOTOGRAMAS_SEGUNDO) % 4, 0, 'REPOSO'

    def _label(self, surface, text, center, size=20, color=(255, 255, 255)) -> None:
        scale = surface.get_width() / s.ANCHO_INTERNO
        font = self.game.assets.font(None, max(1, round(size * scale)))
        label = font.render(text, False, color)
        surface.blit(label, label.get_rect(center=(round(center[0] * scale),
                                                   round(center[1] * scale))))

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        scale = surface.get_width() / s.ANCHO_INTERNO
        self.art.draw_world(surface, self.backdrop, self.time, self.game.reduce_effects)
        def left(text, x, y, size=14, color='#FFF1CC'):
            font = self.game.assets.font(None, max(1, round(size * scale)))
            image = font.render(text, False, color)
            surface.blit(image, (round(x * scale), round(y * scale)))
        left('NUEVA PARTIDA / IDENTIDAD', 30, 27, 10, '#AFC9D7')
        left('ELIGE TU', 30, 55, 29)
        left('PROTAGONISTA', 30, 82, 29)
        for index, label in enumerate(LABELS):
            y = 127 + index * 27
            selected = index == self.menu.index
            if selected:
                panel = pygame.Surface((round(180 * scale), round(23 * scale)), pygame.SRCALPHA)
                panel.fill((6, 19, 33, 225))
                surface.blit(panel, (round(30 * scale), round(y * scale)))
                surface.fill('#63ECED', (round(30 * scale), round(y * scale), max(1, round(2 * scale)), round(23 * scale)))
            left(f'0{index + 1}', 39, y + 7, 10, '#63ECED' if selected else '#8DA6B9')
            left(label, 62, y + 3, 22, '#FFF1CC' if selected else '#B5C9D6')
            if selected:
                left('>', 194, y + 5, 16, '#63ECED')
        left('Misma aventura. Tu elección.', 30, 192, 12, '#D5E4EA')
        name = save.CHARACTERS[self.menu.index]
        if name in self.previews:
            state, index, lift, caption = self._preview_pose()
            frames, reference = self.previews[name][state]
            image, pivot = frames[index]
            glow = pygame.Surface((round(150 * scale), round(28 * scale)), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (5, 15, 28, 185), glow.get_rect())
            pygame.draw.ellipse(glow, (99, 236, 237, 160),
                                (round(15 * scale), round(6 * scale), round(120 * scale),
                                 round(12 * scale)), max(1, round(scale)))
            surface.blit(glow, (round(266 * scale), round(212 * scale)))
            progress = 1 if self.game.reduce_effects else min(1, self.entry_time / ENTRY_TIME)
            ease = progress * progress * (3 - 2 * progress)
            draw_character(surface, (image, pivot, reference),
                           ((340 + 8 * (1 - ease)) * scale, (225 - lift) * scale), 168 * scale)
            left('PIX / TU LUGAR EN LA HISTORIA', 273, 32, 9, '#AFC9D7')
            left(caption, 314, 245, 10, '#63ECED')
        left('Flechas: elegir   Enter / A: comenzar', 30, 239, 10, '#B5C9D6')
        left('Esc / Start: volver', 30, 254, 9, '#8DA6B9')
        if self.error:
            left(self.error, 30, 214, 11, '#FFB7B5')
        if self.confirming:
            rect = pygame.Rect(round(65 * scale), round(78 * scale),
                               round(350 * scale), round(125 * scale))
            surface.fill(s.COLOR_CONTORNO, rect)
            pygame.draw.rect(surface, '#63ECED', rect, max(1, round(scale)))
            self._label(surface, "¿Reemplazar la partida actual?", (240, 98), 21)
            self._label(surface, "Se perderá su progreso. Se conservan las opciones.",
                        (240, 118), 14)
            for index, label in enumerate(self.confirm_menu.options):
                selected = index == self.confirm_menu.index
                self._label(surface, f"> {label} <" if selected else label,
                            (240, 150 + index * 25), 20,
                            s.COLOR_PIX_PENACHO if selected else s.COLOR_PIEDRA)
        return True
