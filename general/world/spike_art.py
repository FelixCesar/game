"""Pinchos detallados dentro del área de peligro existente."""

import pygame


class SpikeArt:
    def __init__(self, assets):
        self.source = assets.image("art/interactivos/pinchos_fuente_v1.png")
        if min(self.source.get_size()) < 256:
            raise ValueError("Fuente de pinchos incompatible")
        self.scaled = {}

    def draw(self, surface, rect):
        if rect.size not in self.scaled:
            self.scaled[rect.size] = pygame.transform.scale(self.source, rect.size)
        surface.blit(self.scaled[rect.size], rect)
