"""Ventana espectral con pestañas, ojos y un indicador sonoro también visual."""
import math
import pygame


class GhostTabArt:
    def __init__(self, assets):
        self.assets = assets

    def draw(self, surface, boss, offset, scale, time, reduced):
        if not boss.active:
            return
        muted = boss.state == 'muted'
        bob = 0 if reduced or muted else math.sin(time*4)*2*scale
        box = pygame.Rect((boss.rect.x-offset[0])*scale, (boss.rect.y-offset[1])*scale+bob,
                          boss.rect.w*scale, boss.rect.h*scale)
        ink, edge = '#24213D', '#87DFE8' if muted else '#EF9AB8'
        pygame.draw.rect(surface, '#12142A', box.move(2*scale, 3*scale), border_radius=round(4*scale))
        pygame.draw.rect(surface, ink, box, border_radius=round(4*scale))
        pygame.draw.rect(surface, edge, box, max(1, round(scale)), border_radius=round(4*scale))
        for index in range(3):
            tab = pygame.Rect(box.x+(2+index*11)*scale, box.y+2*scale, 10*scale, 7*scale)
            pygame.draw.rect(surface, '#9C4767' if index == boss.audible_tab and not muted else '#545373', tab, border_radius=round(scale))
            if index == boss.audible_tab and not muted:
                for bar in range(3):
                    height = (2+bar%2)*scale
                    pygame.draw.line(surface, '#FFE5A2', (tab.x+(3+bar*2)*scale, tab.bottom-scale),
                                     (tab.x+(3+bar*2)*scale, tab.bottom-scale-height), max(1, round(scale)))
        for x in (10, 23):
            pygame.draw.rect(surface, '#DAF4FF', (box.x+x*scale, box.y+14*scale, 5*scale, 6*scale))
            pygame.draw.rect(surface, '#2B253F', (box.x+(x+2)*scale, box.y+16*scale, 2*scale, 3*scale))
        if muted:
            pygame.draw.line(surface, edge, (box.x+14*scale, box.y+27*scale), (box.x+23*scale, box.y+27*scale), max(1, round(scale)))
        else:
            pygame.draw.polygon(surface, '#EF9AB8', ((box.x+16*scale, box.y+24*scale),
                                (box.x+16*scale, box.y+31*scale), (box.x+23*scale, box.y+27*scale)))
        for index in range(4):
            x = box.x+(3+index*8)*scale
            pygame.draw.polygon(surface, edge, ((x, box.bottom-scale), (x+3*scale, box.bottom+3*scale), (x+6*scale, box.bottom-scale)))
        if boss.state in ('warn', 'attack'):
            target = boss.target.move(-offset[0], -offset[1])
            target = pygame.Rect(*(round(v*scale) for v in target))
            pygame.draw.rect(surface, '#FF627E' if boss.state == 'attack' else '#FFD994', target, max(1, round(scale)))
