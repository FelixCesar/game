"""Menú principal con nueva partida, selección y continuación del progreso."""

import pygame

import settings as s
from general.scenes.base_scene import Scene
from general.scenes.character_scene import CharacterScene
from general.scenes.loading_scene import LoadingScene
from general.scenes.options_scene import OptionsScene
from general.ui.menus import Menu
from general.ui.loading_art import LoadingArt

OPTIONS = ("Nueva partida", "Opciones", "Créditos", "Salir")
OPTION_SIZE = s.TITULO_ESCENA_OPCION_TAMANO


class TitleScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.font = game.assets.font(None, OPTION_SIZE)
        self.menu = Menu(OPTIONS, self.font)
        self.art = LoadingArt(game.assets)
        self.backdrop = game.assets.image(LoadingArt.BACKGROUND)
        if min(self.backdrop.get_size()) <= 100:
            self.backdrop = None
        self.time = 0.0
        self._refresh_options()

    def _has_progress(self) -> bool:
        data = self.game.save
        return data["level"] in (*s.NIVELES, "desktop") and bool(
            data["started"] or data["level"] != s.ORDEN_NIVELES[0]
            or data["flags"] or data["glitches"] or data["fragments"]
        )

    def _refresh_options(self) -> None:
        options = ("Continuar", *OPTIONS) if self._has_progress() else OPTIONS
        if options != self.menu.options:
            selected = self.menu.options[self.menu.index]
            self.menu.options = options
            self.menu.index = options.index(selected) if selected in options else 0
            if selected == "Nueva partida" and self.menu.index == 1:
                self.menu.index = 0

    def on_enter(self) -> None:
        self.game.audio.play_music("title.wav")

    def update(self, dt: float) -> None:
        if not self.game.reduce_effects:
            self.time += dt
        self._refresh_options()
        previous = self.menu.index
        choice = self.menu.update(self.game.input)
        if choice:
            self.game.audio.play_sfx("ui_confirm.wav")
        elif self.menu.index != previous:
            self.game.audio.play_sfx("ui_move.wav")
        if choice:
            self._select(choice)

    def _select(self, option: str) -> None:
        if option == "Salir":
            self.game.quit()
        elif option == "Nueva partida":
            selector = CharacterScene(self.game, self._has_progress())
            selector.time = self.time
            self.game.scenes.push(selector)
        elif option == "Continuar":
            level = self.game.save["level"]
            if level not in (*s.NIVELES, "desktop"):
                level = s.ORDEN_NIVELES[0]
            self.game.scenes.push(LoadingScene(self.game, level))
        elif option == 'Créditos':
            from general.scenes.credits_scene import CreditsScene
            self.game.scenes.push(CreditsScene(self.game))
        else:
            self.game.scenes.push(OptionsScene(self.game))

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_CONTORNO)
        self._draw_content(surface)

    def _draw_content(self, surface: pygame.Surface) -> None:
        self.art.draw(surface, self.backdrop, 0, '', '', False, self.time,
                      self.game.reduce_effects, menu=self.menu)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        self._draw_content(surface)
        return True
