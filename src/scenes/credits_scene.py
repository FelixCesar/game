"""Fin de la demo: "Conexión restablecida. Continuará…" y créditos que suben."""

import pygame

import settings as s
from src.scenes.base_scene import Scene

TITLE_LINES = 2  # las primeras líneas van en grande
LINES = (
    "Conexión restablecida.",
    "Continuará...",
    "",
    "NULL - demo",
    "Proyecto académico sin fines comerciales",
    "",
    "Diseño, código y arte",
    "El equipo de NULL",
    "",
    "Hecho con",
    "Python + pygame-ce",
    "Tiled, pytmx, numpy y Pillow",
    "",
    "Windows, Chrome y las demás marcas",
    "pertenecen a sus dueños",
    "y aparecen solo como parodia.",
    "",
    "Gracias por jugar.",
)
BIG_FONT, SMALL_FONT = 24, 14
LINE_GAP = 6
END_PAUSE = 2.0


class CreditsScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.big = game.assets.font(None, BIG_FONT)
        self.small = game.assets.font(None, SMALL_FONT)
        self.y = float(s.INTERNAL_HEIGHT)
        self.end_wait = END_PAUSE

    def on_enter(self) -> None:
        self.game.audio.play_music("title.ogg")

    def _height(self) -> int:
        return sum(
            (self.big if i < TITLE_LINES else self.small).get_height() + LINE_GAP
            for i in range(len(LINES))
        )

    def update(self, dt: float) -> None:
        inp = self.game.input
        if inp.pressed("confirm") or inp.pressed("pause"):
            self.game.scenes.pop()
            return
        self.y -= s.CREDITS_SPEED * dt
        if self.y + self._height() < 0:
            self.end_wait -= dt
            if self.end_wait <= 0:
                self.game.scenes.pop()

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_OUTLINE)
        y = round(self.y)
        for i, line in enumerate(LINES):
            font = self.big if i < TITLE_LINES else self.small
            color = s.COLOR_GLITCH_GREEN if i < TITLE_LINES else (255, 255, 255)
            text = font.render(line, False, color)
            surface.blit(text, text.get_rect(midtop=(surface.get_width() // 2, y)))
            y += font.get_height() + LINE_GAP
