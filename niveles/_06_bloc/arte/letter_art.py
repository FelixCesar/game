"""Diez poses de tinta originales, sin reducir la fuente a un sprite de 16 px."""
from niveles._06_bloc import config as cfg

import pygame

from niveles._06_bloc.enemigos.loose_letter import LooseLetter


class LetterArt:
    HEIGHT = cfg.LETRA_ARTE_ALTO
    ANTICIPATION = .16
    HERIDA_TIEMPO = .12

    SOURCES={glyph:f'art/notepad/letra_{glyph.lower()}_movimiento_v2.png' for glyph in LooseLetter.GLYPHS}

    def __init__(self,assets,glyph='L'):
        source=assets.image(self.SOURCES[glyph]);width,height=source.get_size()
        if width<600 or not source.get_masks()[3]:raise ValueError('Fuente de letras incompatible')
        frames=[]
        for row in range(2):
            for col in range(5):
                rect=pygame.Rect(round(col*width/5),round(row*height/2),round((col+1)*width/5)-round(col*width/5),round((row+1)*height/2)-round(row*height/2))
                cell=source.subsurface(rect);bounds=cell.get_bounding_rect(min_alpha=200)
                if not bounds.w:raise ValueError('Pose de letra vacia')
                frames.append(cell.subsurface(bounds))
        self.frames=tuple(frames);self.reference=self.frames[0].get_height();self.scaled={}

    @classmethod
    def pose(cls,enemy,reduced=False):
        if enemy.flash.active:return 8
        if enemy.landing.active:return 7
        if not enemy.on_ground and (enemy.air_time>0 or enemy.vel.y):
            if enemy.vel.y<0 and enemy.air_time<.07:return 3
            if enemy.vel.y<-40:return 4
            if enemy.vel.y<=40:return 5
            return 6
        if reduced:return 0
        if enemy.hop.remaining<.08:return 2
        if enemy.hop.remaining<cls.ANTICIPATION:return 1
        return 0

    def draw(self, surface, rect, pose, scale, alpha=255):
        frame = self.frames[pose]
        height = max(1, round(self.HEIGHT * scale))
        key = pose, height
        if key not in self.scaled:
            self.scaled[key] = pygame.transform.scale(frame, (max(1, round(frame.get_width() * height / self.reference)), max(1,round(frame.get_height()*height/self.reference))))
        image = self.scaled[key]
        if alpha < 255:
            image = image.copy()
            image.set_alpha(alpha)
        # El glifo conserva su lectura incluso cuando el enemigo cambia de dirección.
        dest = image.get_rect(midbottom=(round(rect.centerx * scale), round(rect.bottom * scale)))
        surface.blit(image, dest)

    def draw_defeat(self, surface, rect, remaining, scale, reduced):
        elapsed = LooseLetter.DEFEAT_TIME - remaining
        pose = 8 if elapsed < self.HERIDA_TIEMPO or reduced else 9
        self.draw(surface, rect, pose, scale, round(255 * max(0, min(1, remaining / LooseLetter.DEFEAT_TIME))))
