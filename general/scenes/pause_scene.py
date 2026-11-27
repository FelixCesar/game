"""Pausa superpuesta: Continuar, Reiniciar nivel, Opciones, Salir al menú."""

import pygame

import settings as s
from general.scenes.base_scene import Scene
from general.scenes.options_scene import OptionsScene
from general.ui.menus import Menu

OPTIONS = ("Continuar", "Reiniciar nivel", "Opciones", "Salir al menú")
DIM_ALPHA = s.PAUSA_ESCENA_OSCURECIMIENTO_OPACIDAD
FONT_SIZE = s.PAUSA_ESCENA_FUENTE_TAMANO


class PauseScene(Scene):
    transparent = True

    def __init__(self, game, level) -> None:
        super().__init__(game)
        self.level = level
        self.font = game.assets.font(None, FONT_SIZE)
        self.menu = Menu(OPTIONS, self.font)

    def on_enter(self):
        pause=getattr(self.level,'pause_music',None)
        if pause:pause()

    def update(self, dt: float) -> None:
        if self.game.input.pressed("pause"):
            self.game.audio.play_sfx('ui_back.wav')
            self.game.scenes.pop()
            return
        previous = self.menu.index
        choice = self.menu.update(self.game.input)
        if previous != self.menu.index:
            self.game.audio.play_sfx('ui_move.wav')
        if choice:
            self.game.audio.play_sfx('ui_confirm.wav')
        if choice == "Continuar":
            self.game.scenes.pop()
        elif choice == "Reiniciar nivel":
            self.game.scenes.pop()
            self.level.restart()
        elif choice == "Opciones":
            self.game.scenes.push(OptionsScene(self.game))
        elif choice == "Salir al menú":
            self.game.scenes.pop()
            self.game.scenes.pop()
            from general.scenes.title_scene import TitleScene
            self.game.scenes.replace(TitleScene(self.game))

    def draw(self, surface: pygame.Surface) -> None:
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, DIM_ALPHA))
        surface.blit(dim, (0, 0))
        panel = pygame.Rect(0, 0, 280, 222)
        panel.center = surface.get_rect().center
        surface.fill('#101F30', panel)
        pygame.draw.rect(surface, '#3A5568', panel, 1)
        for x, direction in ((panel.left, 1), (panel.right - 1, -1)):
            pygame.draw.line(surface, '#63ECED', (x, panel.top), (x + direction * 16, panel.top), 2)
        small = self.game.assets.font(None, 12)
        title = self.game.assets.font(None, 28).render('PAUSA', False, '#FFF1CC')
        surface.blit(title, (panel.x + 18, panel.y + 22))
        tag = small.render('NULL / TU AVENTURA EN ESPERA', False, '#AFC9D7')
        surface.blit(tag, (panel.x + 18, panel.y + 9))
        frags = self.font.render(
            f"Fragmentos </>: {self.level.fragments_collected}/{self.level.fragments_total}",
            False,
            s.COLOR_PIX_PENACHO,
        )
        surface.blit(frags, (panel.x + 18, panel.y + 53))
        for index, option in enumerate(self.menu.options):
            row = pygame.Rect(panel.x + 12, panel.y + 75 + index * 31, panel.w - 24, 27)
            selected = index == self.menu.index
            surface.fill('#263D50' if selected else '#142739', row)
            if selected:
                pygame.draw.rect(surface, '#D7B96D', row, 1)
                surface.fill('#63ECED', (row.x, row.y + 4, 3, row.h - 8))
            text = self.font.render(('> ' if selected else '') + option, False,
                                    '#FFF1CC' if selected else '#AFC9D7')
            surface.blit(text, text.get_rect(midleft=(row.x + 12, row.centery)))
        hint = small.render('Enter / A: elegir    Esc / Start: continuar', False, '#AFC9D7')
        surface.blit(hint, hint.get_rect(midbottom=(panel.centerx, panel.bottom - 8)))
