"""Compañero Cursor desde poses originales, dibujadas a resolución final."""

import pygame


class CursorArt:
    def __init__(self, assets):
        source = assets.image('art/escritorio/cursor_fuente_v1.png')
        if source.get_size() != (2172, 724):
            raise ValueError('Fuente de Cursor incompatible')
        self.frames = tuple(source.subsurface((index * 543, 140, 543, 470)) for index in range(4))
        self.scaled = {}

    @staticmethod
    def pose(player, time, pointing, reduced):
        if reduced:
            return 0
        if not player.on_ground:
            return 2
        if pointing:
            return 3
        return 1 if time % 3.6 > 3.4 else 0

    def draw(self, surface, box, player, time, pointing, reduced, scale):
        index = self.pose(player, time, pointing, reduced)
        size = (max(1, round(543 * 24 * scale / 450)), max(1, round(470 * 24 * scale / 450)))
        key = index, size, player.rect.centerx < box.centerx
        if key not in self.scaled:
            image = pygame.transform.scale(self.frames[index], size)
            if key[2]:
                image = pygame.transform.flip(image, True, False)
            self.scaled[key] = image
        image = self.scaled[key]
        dest = image.get_rect(midbottom=(round((box.x + 15) * scale), round((box.bottom - 1) * scale)))
        surface.blit(image, dest)
        return dest
