"""Clip: Pix ignora la colisión de `glitch_walls`; al terminar se le saca de cualquier sólido."""

from __future__ import annotations

import pygame

import settings as s
from general.glitches.base_glitch import BaseGlitch

# Desplazamientos ordenados del más cercano al más lejano (se calculan una sola vez)
R = s.CLIP_EMPUJE_RADIO
OFFSETS = sorted(
    ((dx, dy) for dx in range(-R, R + 1) for dy in range(-R, R + 1)),
    key=lambda d: d[0] * d[0] + d[1] * d[1],
)


def nearest_free(rect: pygame.Rect, level) -> pygame.Rect | None:
    """Rectángulo libre de sólidos más cercano a `rect`, o None si no hay en el radio."""
    for dx, dy in OFFSETS:
        candidate = rect.move(dx, dy)
        if not level.solids_in(candidate):
            return candidate
    return None


class Clip(BaseGlitch):
    name = "clip"
    label = "Clip"
    stability_cost = s.CLIP_COSTE
    duration = s.CLIP_DURACION
    cooldown = s.CLIP_RECARGA

    def activate(self, player, level) -> None:
        player.clipping = True

    def deactivate(self, player, level) -> None:
        player.clipping = False
        if not level.solids_in(player.rect):
            return
        free = nearest_free(player.rect, level)
        if free is None:
            player.respawn()  # atrapado en una pared gruesa: vuelve al checkpoint
            return
        player.rect.topleft = free.topleft
        player.pos.update(free.topleft)
        player.vel.y = 0
