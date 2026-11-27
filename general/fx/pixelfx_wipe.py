"""Reproduce la exportación PNG de PixelFX; no ejecuta JavaScript durante el juego."""
from general.core.resources import resource_path
import json

import pygame

from general.core.assets import Assets


class PixelFXWipe:
    SHEET = 'art/efectos/pixelfx/glitch-wipe.png'
    METADATA = 'art/efectos/pixelfx/glitch-wipe.json'

    def __init__(self, assets: Assets) -> None:
        data = json.loads((resource_path(self.METADATA, assets.root)).read_text(encoding='utf-8'))
        meta = data['meta']['pixelfx']
        sheet = assets.image(self.SHEET)
        if (meta['id'] != 'transitions/glitch-wipe' or meta['loop']
                or meta['fps'] <= 0 or len(data['frames']) != meta['frames']
                or len(data['frames']) < 2):
            raise ValueError('Metadatos de glitch-wipe incompatibles')
        frames = []
        for item in data['frames']:
            rect = pygame.Rect(*(item['frame'][key] for key in ('x', 'y', 'w', 'h')))
            if (item['rotated'] or item['trimmed'] or list(rect.size) != meta['frameSize']
                    or not sheet.get_rect().contains(rect)):
                raise ValueError('Fotograma de glitch-wipe incompatible')
            frames.append(sheet.subsurface(rect))
        self.frames = tuple(frames)
        self.fps = meta['fps']
        self.duration = (len(self.frames) - 1) / self.fps
        self.scaled = {}

    def draw(self, surface: pygame.Surface, time: float) -> None:
        if not 0 <= time < self.duration:
            return
        index = int(time * self.fps + 1e-8)
        if index == 0:
            return
        size = surface.get_size()
        if size not in self.scaled or self.scaled[size][0] != index:
            if size not in self.scaled and len(self.scaled) >= 2:
                self.scaled.clear()
            self.scaled[size] = index, pygame.transform.scale(self.frames[index], size)
        surface.blit(self.scaled[size][1], (0, 0))
