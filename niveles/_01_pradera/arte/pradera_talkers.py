"""Presentación detallada de Lorem y carteles, sin modificar su alcance de interacción."""

import pygame

from general.core.assets import Assets
from general.entities.character_art import draw_character
from general.entities.npc import Npc


class TalkerArt:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        source = assets.image("art/interactivos/aldeano_cartel_fuente_v1.png")
        if source.get_size() != (2172, 724):
            raise ValueError("Fuente de aldeano y carteles incompatible")
        self.npc_frames = (
            (source.subsurface((220, 102, 346, 568)), 154, 568),
            (source.subsurface((890, 102, 400, 568)), 208, 568),
        )
        self.sign = (source.subsurface((1590, 210, 438, 461)), 219, 461)

    def draw(
        self, surface: pygame.Surface, talker, offset: tuple[int, int], scale: float,
        near: bool, player_x: float, pose: int | None = None,
    ) -> pygame.Rect:
        npc = isinstance(talker, Npc)
        frame = self.npc_frames[int(near) if pose is None else pose] if npc else self.sign
        height = 18 if npc else 14
        facing = -1 if npc and player_x > talker.rect.centerx else 1
        feet = ((talker.rect.centerx - offset[0]) * scale,
                (talker.rect.bottom - offset[1]) * scale)
        body = draw_character(surface, frame, feet, height * scale, facing)
        if not npc:
            font = self.assets.font(None, max(12, round(3.2 * scale)))
            text = font.render("TODO", False, "#FFF1C1")
            surface.blit(text, text.get_rect(center=(body.centerx, body.top + round(body.h * .35))))
        return body

    def draw_prompt(
        self, surface: pygame.Surface, body: pygame.Rect, label: str, scale: float
    ) -> pygame.Rect:
        font = self.assets.font(None, max(16, round(4 * scale)))
        text = font.render(label, False, "#FFF1C1")
        key = max(18, round(4 * scale))
        height = max(key, text.get_height()) + 8
        box = pygame.Rect(0, 0, key + text.get_width() + 18, height)
        box.midbottom = (body.centerx, body.top - 8)
        box.clamp_ip(surface.get_rect().inflate(-8, -8))
        surface.fill("#202433", box)
        pygame.draw.rect(surface, "#D7B96D", box, 1)
        button = pygame.Rect(box.x + 4, box.centery - key // 2, key, key)
        pygame.draw.rect(surface, "#FFF1C1", button, 1)
        x, y = button.center
        pygame.draw.line(surface, "#FFF1C1", (x, y + key // 4), (x, y - key // 4), 2)
        pygame.draw.lines(surface, "#FFF1C1", False,
                          ((x - key // 5, y), (x, y - key // 4), (x + key // 5, y)), 2)
        surface.blit(text, (button.right + 6, box.centery - text.get_height() // 2))
        return box
