"""Burbujas y avatares animados del Grupo Familiar, dibujados como interfaz de chat."""
import math
import pygame


class FamilyGroupArt:
    COLORS = ('#85DDB6', '#D9B4EE', '#E7BC78')

    def __init__(self, assets):
        self.assets = assets

    def draw(self, surface, boss, offset, scale, time, reduced):
        if not boss.active:
            return
        x, y = (boss.rect.centerx-offset[0])*scale, (boss.rect.centery-offset[1])*scale
        bob = 0 if reduced or boss.verified else math.sin(time*4)*2*scale
        spread = (5 if boss.verified else 11 if boss.state == 'warn' else 16)*scale
        for index, color in enumerate(self.COLORS):
            angle = index*math.tau/3 + (0 if reduced else time*.7)
            cx, cy = x+math.cos(angle)*spread, y+math.sin(angle)*spread*.55+bob
            card = pygame.Rect(cx-12*scale, cy-9*scale, 24*scale, 18*scale)
            pygame.draw.rect(surface, '#0A232B', card.move(0, 2*scale), border_radius=round(3*scale))
            pygame.draw.rect(surface, '#185747' if boss.verified else '#335B57', card, border_radius=round(3*scale))
            pygame.draw.rect(surface, '#67DFFD' if boss.verified else color, card, max(1, round(scale)), border_radius=round(3*scale))
            pygame.draw.polygon(surface, color, (card.bottomright, (card.right-5*scale, card.bottom), (card.right+2*scale, card.bottom+3*scale)))
            for dx in (-4, 4):
                pygame.draw.rect(surface, '#F2F8E7', (cx+(dx-1)*scale, cy-2*scale, 3*scale, 4*scale))
                pygame.draw.rect(surface, '#16303B', (cx+dx*scale, cy-scale, scale, 2*scale))
        font = self.assets.font(None, max(10, round(8*scale)))
        text = 'VERIFICADO' if boss.verified else 'REENVIADO'
        label = font.render(text, False, '#7BE2FE' if boss.verified else '#FFE3A2')
        surface.blit(label, label.get_rect(midbottom=(x, y-18*scale)))
        if not boss.verified and boss.state in ('warn', 'attack'):
            target = boss.target.move(-offset[0], -offset[1])
            target = pygame.Rect(*(round(v*scale) for v in target))
            color = '#F16A7D' if boss.state == 'attack' else '#FFE3A2'
            pygame.draw.rect(surface, color, target, max(1, round(scale)))
            if boss.state == 'attack':
                for px in range(target.left, target.right, max(3, round(5*scale))):
                    amplitude = (2 if reduced else 2+int(abs(math.sin(time*18+px))*4))*scale
                    pygame.draw.line(surface, color, (px, target.centery-amplitude), (px, target.centery+amplitude), max(1, round(scale)))
