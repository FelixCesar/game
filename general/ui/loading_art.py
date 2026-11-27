"""Carga cinematográfica: arte a resolución final y señal rota detrás de los textos."""

import pygame

from general.fx.digital_corruption import draw_signal_patch


class LoadingArt:
    BACKGROUND = 'art/inicio/mundo_corrupto_v1.png'
    INK = '#09101E'
    PAPER = '#FFF1CC'
    CYAN = '#63ECED'
    PINK = '#F352BD'
    PATCHES = ((266, 24, 92, 5), (347, 98, 102, 8), (211, 157, 74, 5), (315, 180, 132, 7))

    def __init__(self, assets):
        self.assets = assets
        self.backdrops = {}

    def draw_world(self, surface, background, time, reduced):
        scale = surface.get_width() / 480
        width, height = surface.get_size()
        key = id(background), surface.get_size()
        if key not in self.backdrops:
            if len(self.backdrops) >= 4:
                self.backdrops.clear()
            backdrop = pygame.Surface(surface.get_size())
            backdrop.fill(self.INK)
            if background is not None:
                factor = max(width / background.get_width(), height / background.get_height())
                image = pygame.transform.scale(background, (round(background.get_width() * factor),
                                                            round(background.get_height() * factor)))
                backdrop.blit(image, image.get_rect(center=(width // 2, height // 2)))
            # Protege el título y la lectura sin encerrar la ilustración en una tarjeta.
            shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            for x in range(round(260 * scale)):
                alpha = round(170 * max(0, 1 - x / (260 * scale)))
                shade.fill((4, 8, 19, alpha), (x, 0, 1, height))
            shade.fill((4, 8, 19, 225), (0, round(201 * scale), width, height))
            backdrop.blit(shade, (0, 0))
            self.backdrops[key] = backdrop
        surface.blit(self.backdrops[key], (0, 0))
        phase = 0 if reduced else int(time * 3) % 3
        for index, patch in enumerate(self.PATCHES):
            rect = pygame.Rect(*(round(value * scale) for value in patch))
            draw_signal_patch(surface, rect, index + 3, phase, 95 if reduced else 185)

    def draw(self, surface, background, ratio, status, error, boot, time, reduced, menu=None):
        self.draw_world(surface, background, time, reduced)
        scale = surface.get_width() / 480

        def label(text, x, y, size, color, right=False):
            font = self.assets.font(None, max(1, round(size * scale)))
            image = font.render(text, False, color)
            rect = image.get_rect(topleft=(round(x * scale), round(y * scale)))
            if right:
                rect.right = round(x * scale)
            surface.blit(image, rect)
            return image, rect

        label('CROWN QUEST / UN MUNDO SIN TERMINAR', 30, 27, 10, '#BDD4DD')
        title, dest = label('NULL', 27, 53, 96, self.PAPER)
        if not reduced and int(time * 4) % 9 == 3:
            strip = pygame.Rect(0, title.get_height() // 2, title.get_width(), max(1, round(3 * scale)))
            surface.blit(title, (dest.x + round(3 * scale), dest.y + strip.y), strip)
        surface.fill(self.CYAN, (round(30 * scale), round(122 * scale), round(24 * scale), max(1, round(scale))))
        surface.fill(self.PINK, (round(56 * scale), round(122 * scale), round(8 * scale), max(1, round(scale))))
        if menu is not None:
            for index, option in enumerate(menu.options):
                y = 132 + index * (16 if len(menu.options) > 4 else 18)
                selected = index == menu.index
                if selected:
                    box = pygame.Surface((round(192 * scale), round(17 * scale)), pygame.SRCALPHA)
                    box.fill((8, 20, 35, 230))
                    surface.blit(box, (round(30 * scale), round(y * scale)))
                    surface.fill(self.CYAN, (round(30 * scale), round(y * scale), max(1, round(2 * scale)), round(17 * scale)))
                label(f'{index + 1:02}', 39, y + 5, 9, self.CYAN if selected else '#809DAF')
                label(option, 59, y + 2, 19, self.PAPER if selected else '#B2C8D5')
                if selected:
                    label('>', 209, y + 3, 16, self.CYAN)
            descriptions = {'Continuar': 'Retoma tu historia.', 'Nueva partida': 'Cruza al otro lado de la pantalla.',
                            'Opciones': 'Prepara tu experiencia.', 'Créditos': 'Detrás de NULL.',
                            'Salir': 'Vuelve al mundo real.'}
            label(descriptions[menu.options[menu.index]], 30, 216, 12, self.PAPER)
            label('W / S o flechas: elegir   Enter / A: aceptar', 30, 239, 10, '#A6B9CA')
            label('NULL / CROWN QUEST', 450, 253, 8, '#8198AC', right=True)
            return
        label('EL MUNDO SE ROMPE.', 30, 135, 13, self.PAPER)
        label('TU HISTORIA APENAS COMIENZA.', 30, 150, 10, '#C4D3DE')

        ratio = max(0, min(1, ratio))
        label(('ABRIENDO CROWN QUEST' if boot else 'RECONSTRUYENDO EL MUNDO')
              if not error else 'SEÑAL INTERRUMPIDA', 30, 209, 10,
              self.CYAN if not error else '#FFB7B5')
        label(f'{round(ratio * 100):02}%', 450, 201, 28, self.PAPER, right=True)
        bar = pygame.Rect(round(30 * scale), round(228 * scale), round(420 * scale), max(2, round(3 * scale)))
        surface.fill('#314254', bar)
        fill = bar.copy()
        fill.w = round(fill.w * ratio)
        surface.fill(self.CYAN, fill)
        if boot:
            for step in range(1, 4):
                x = bar.x + round(bar.w * step / 4)
                surface.fill(self.INK, (x, bar.y, max(1, round(scale)), bar.h))
        if fill.w:
            tip = pygame.Rect(fill.right - max(1, round(2 * scale)), bar.y, max(1, round(2 * scale)), bar.h)
            surface.fill(self.PINK, tip)
        label(error or status, 30, 238, 11, '#DBE5EB')
        if error and boot:
            label('Enter / A: reintentar', 450, 251, 10, self.PAPER, right=True)
        else:
            label('Esc / Start: salir' if boot else 'Esc / Start: volver', 450, 251, 10, '#A6B9CA', right=True)
        label('NULL / CROWN QUEST', 30, 253, 8, '#8198AC')
