"""Poses del Guardián sincronizadas con los temporizadores del combate."""
from niveles._02_castillo import config as cfg

import pygame
import settings as s

from general.entities.character_art import draw_character
from niveles._01_pradera.arte.pradera_art import PraderaArt
from general.fx.digital_corruption import draw_signal_patch


class GuardianArt:
    def __init__(self, assets):
        self.assets = assets
        source = assets.image("art/enemigos/guardian_fase1_fuente_v1.png")
        if source.get_size() != (2172, 724):
            raise ValueError("Fuente de Guardián incompatible")
        self.frames = tuple((source.subsurface((i * 543, 110, 543, 540)), 280, 460)
                            for i in range(4))
        second = assets.image("art/enemigos/guardian_fase2_fuente_v1.png")
        if second.get_size() != (2172, 724):
            raise ValueError("Fuente de segunda fase incompatible")
        self.frames += tuple((second.subsurface((i * 543, 90, 543, 570)), 280, 460)
                             for i in range(4))

    @staticmethod
    def pose(boss, player, time):
        if boss.slash.active:
            return 3
        if boss.windup.active:
            return 2
        if boss.vel.y:
            return 4 if boss.vel.y < 0 else 5
        walking = boss.active and abs(player.rect.centerx - boss.rect.centerx) > 8
        return int(time * 6) % 2 if walking else 0

    def draw(self, surface, boss, player, offset, scale, time, reduce_effects):
        def screen(rect):
            return pygame.Rect(round((rect.x - offset[0]) * scale),
                               round((rect.y - offset[1]) * scale),
                               round(rect.w * scale), round(rect.h * scale))

        if not boss.flash.active or reduce_effects:
            draw_character(surface, self.frames[self.pose(boss, player, time)],
                           ((boss.rect.centerx - offset[0]) * scale,
                            (boss.rect.bottom - offset[1]) * scale),
                           boss.rect.h * scale, boss.facing)
        if boss.windup.active:
            body = screen(boss.rect)
            # Aviso estable, sin el parpadeo del dibujo provisional.
            pygame.draw.line(surface, "#FFE08A", (body.centerx, body.top - 4 * scale),
                             (body.centerx, body.top - 2 * scale), max(2, round(scale)))
        if slash := boss.attack_rect():
            PraderaArt._draw_sword_arc(surface, screen(slash), boss.facing, scale)
        if shield := boss.blocker():
            boundary = screen(shield)
            pygame.draw.rect(surface, "#101824", boundary, max(2, round(scale)))
            pygame.draw.rect(surface, "#55DFED", boundary, max(1, round(scale / 3)))
            phase = 0 if reduce_effects else int(time * 4) % 3
            edge = max(2, round(scale))
            for band in (pygame.Rect(boundary.x, boundary.y, boundary.w, edge),
                         pygame.Rect(boundary.x, boundary.bottom - edge, boundary.w, edge),
                         pygame.Rect(boundary.x, boundary.y, edge, boundary.h),
                         pygame.Rect(boundary.right - edge, boundary.y, edge, boundary.h)):
                draw_signal_patch(surface, band, 7, phase, 180)
        if boss.active and boss.phase == 2:
            label = "Clip: entra y ataca" if boss.shield_up else "Escudo abierto"
            font = self.assets.font(None, max(14, round(3 * scale)))
            text = font.render(label, False, "#55DFED" if boss.shield_up else "#FFE08A")
            anchor = screen(boss.blocker() or boss.rect)
            box = text.get_rect(midbottom=(anchor.centerx, anchor.top - round(3 * scale))).inflate(8, 4)
            if anchor.colliderect(surface.get_rect()):
                box.clamp_ip(surface.get_rect())
                surface.fill("#101824", box)
                surface.blit(text, text.get_rect(center=box.center))

    def draw_defeat(self, surface, rect, remaining, facing, offset, scale):
        index = 6 if remaining > cfg.GUARDIAN_DERROTA_TIEMPO / 2 else 7
        draw_character(surface, self.frames[index],
                       ((rect.centerx - offset[0]) * scale, (rect.bottom - offset[1]) * scale),
                       rect.h * scale, facing)
