"""Derrota: reintentar desde el punto de control o volver al menú."""

import pygame

from general.scenes.base_scene import Scene
from general.ui.fake_window import FONT_SIZE, FakeWindow

BUTTONS = ("Reintentar", "Volver al menú")


class DeathScene(Scene):
    transparent = True

    def __init__(self, game, level) -> None:
        super().__init__(game)
        self.level = level
        font = game.assets.font(None, FONT_SIZE)
        message = ["ERROR: player.exe dejó de funcionar."]
        self.window = FakeWindow(font, "player.exe", message, BUTTONS)

    def on_enter(self) -> None:
        pause = getattr(self.level, 'pause_music', None)
        if pause:
            pause()
        self.game.audio.stop_music()
        self.game.audio.play_sfx("error.wav")

    def update(self, dt: float) -> None:
        previous = self.window.index
        choice = self.window.update(self.game.input)
        if previous != self.window.index:
            self.game.audio.play_sfx('ui_move.wav')
        if choice:
            self.game.audio.play_sfx('ui_confirm.wav')
        if choice == "Reintentar":
            self.game.scenes.pop()
            self.level.retry()
        elif choice == "Volver al menú":
            self.game.scenes.pop()
            self.game.scenes.pop()
            from general.scenes.title_scene import TitleScene
            self.game.scenes.replace(TitleScene(self.game))

    def draw(self, surface: pygame.Surface) -> None:
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 180))
        surface.blit(dim, (0, 0))
        panel = pygame.Rect(0, 0, 300, 172)
        panel.center = surface.get_rect().center
        surface.fill('#101F30', panel)
        pygame.draw.rect(surface, '#3A5568', panel, 1)
        pygame.draw.line(surface, '#EB7978', panel.topleft, panel.topright, 2)

        def label(text, size, y, color):
            font = self.game.assets.font(None, size)
            image = font.render(text, False, color)
            surface.blit(image, (panel.x + 18, panel.y + y))

        label('NULL / ARCHIVO INTERRUMPIDO', 12, 10, '#EB7978')
        label('PIX HA CAÍDO', 28, 29, '#FFF1CC')
        label('Tu aventura puede continuar.', 16, 60, '#AFC9D7')
        checkpoint = 'Último punto de control' if self.level.checkpoint else 'Comienzo del nivel'
        label(f'Reintentar: {checkpoint}', 14, 80, '#D7B96D')
        for index, text in enumerate(BUTTONS):
            button = pygame.Rect(panel.x + 14 + index * 140, panel.y + 112, 132, 28)
            selected = index == self.window.index
            surface.fill('#263D50' if selected else '#142739', button)
            pygame.draw.rect(surface, '#D7B96D' if selected else '#3A5568', button, 1)
            image = self.window.font.render(('> ' if selected else '') + text, False,
                                            '#FFF1CC' if selected else '#AFC9D7')
            surface.blit(image, image.get_rect(center=button.center))
        hint = self.game.assets.font(None, 12).render('Izq. / der.: elegir    Enter / A: confirmar', False, '#AFC9D7')
        surface.blit(hint, hint.get_rect(midbottom=(panel.centerx, panel.bottom - 9)))
