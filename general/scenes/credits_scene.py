"""Créditos accesibles desde el menú, con lectura manual al reducir efectos."""

import pygame

import settings as s
from general.scenes.base_scene import Scene

TITLE_LINES = s.CREDITOS_ESCENA_TITULO_LINEAS
LINES = (
    "NULL - demo",
    "Un mundo sin terminar",
    "",
    "Proyecto académico sin fines comerciales",
    "",
    "Diseño, código y arte",
    "El equipo de NULL",
    "",
    "Hecho con",
    "Python + pygame-ce",
    "Tiled, pytmx, numpy y Pillow",
    "",
    "Efectos PixelFX (MIT)",
    "Patch / Hugo Duprez",
    "",
    "Windows, Chrome y las demás marcas",
    "pertenecen a sus dueños",
    "y aparecen solo como parodia.",
    "",
    "Gracias por jugar.",
)
BIG_FONT, SMALL_FONT = 24, 14
LINE_GAP = s.CREDITOS_ESCENA_LINEA_SEPARACION
END_PAUSE = s.CREDITOS_ESCENA_FIN_PAUSA
VIEW_TOP = s.CREDITOS_ESCENA_VISTA_SUPERIOR
VIEW_BOTTOM = s.CREDITOS_ESCENA_VISTA_INFERIOR
START_Y = s.CREDITOS_ESCENA_INICIO_Y


class CreditsScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.big = game.assets.font(None, BIG_FONT)
        self.small = game.assets.font(None, SMALL_FONT)
        self.y = float(START_Y)
        self.end_wait = END_PAUSE

    def on_enter(self) -> None:
        self.game.audio.play_music("title.wav")

    def _height(self) -> int:
        return sum(
            (self.big if i < TITLE_LINES else self.small).get_height() + LINE_GAP
            for i in range(len(LINES))
        )

    def update(self, dt: float) -> None:
        inp = self.game.input
        if inp.pressed("confirm") or inp.pressed("pause"):
            self.game.audio.play_sfx('ui_back.wav')
            self.game.scenes.pop()
            return
        if self.game.reduce_effects:
            direction = int(inp.pressed('down')) - int(inp.pressed('up'))
            self.y = max(VIEW_TOP - self._height() + self.small.get_height(),
                         min(START_Y, self.y - direction * 3 * (self.small.get_height() + LINE_GAP)))
            return
        self.y -= s.CREDITOS_VELOCIDAD * max(0, dt)
        if self.y + self._height() < VIEW_TOP:
            self.end_wait -= dt
            if self.end_wait <= 0:
                self.game.scenes.pop()

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill('#081321')
        panel = pygame.Rect(20, VIEW_TOP - 4, surface.get_width() - 40, VIEW_BOTTOM - VIEW_TOP + 8)
        surface.fill('#101F30', panel)
        pygame.draw.rect(surface, '#385265', panel, 1)
        tag = self.small.render('NULL / CROWN QUEST', False, '#AFC9D7')
        surface.blit(tag, (28, 12))
        title = self.big.render('CRÉDITOS', False, '#FFF1CC')
        surface.blit(title, (28, 28))
        pygame.draw.line(surface, '#63ECED', (28, 50), (76, 50), 2)
        previous = surface.get_clip()
        surface.set_clip(previous.clip(pygame.Rect(28, VIEW_TOP, surface.get_width() - 56,
                                                   VIEW_BOTTOM - VIEW_TOP)))
        y = round(self.y)
        for i, line in enumerate(LINES):
            font = self.big if i < TITLE_LINES else self.small
            color = '#D7B96D' if i < TITLE_LINES else '#CFDEE6'
            text = font.render(line, False, color)
            surface.blit(text, text.get_rect(midtop=(surface.get_width() // 2, y)))
            y += font.get_height() + LINE_GAP
        surface.set_clip(previous)
        hint = ('Arriba / abajo: leer   ' if self.game.reduce_effects else '') + 'Enter / A o Esc: volver'
        image = self.game.assets.font(None, 12).render(hint, False, '#AFC9D7')
        surface.blit(image, image.get_rect(midbottom=(surface.get_width() // 2, surface.get_height() - 12)))
