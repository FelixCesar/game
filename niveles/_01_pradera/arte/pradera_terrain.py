"""Terreno modular desde el arte elegido, independiente de los gids y la colisión."""

import pygame

from general.core.assets import Assets


class PraderaTerrain:
    def __init__(self, assets: Assets) -> None:
        source = assets.image("art/pradera/terreno_fuente_v2.png")
        crops = {
            "top": (464, 194, 588, 62),
            "left_top": (440, 194, 24, 62), "right_top": (1052, 194, 28, 62),
            "left": (440, 256, 24, 170), "right": (1052, 256, 28, 170),
            "bottom": (464, 426, 588, 14),
            "left_bottom": (440, 426, 24, 14), "right_bottom": (1052, 426, 28, 14),
            "wood_left": (1080, 702, 92, 91), "wood": (1172, 702, 184, 43),
            "wood_right": (1356, 702, 92, 91),
        }
        self.pieces = {name: source.subsurface(rect) for name, rect in crops.items()}
        soil = assets.image("art/pradera/relleno_tierra_fuente_v1.png")
        if min(soil.get_size()) < 256:
            raise ValueError("Relleno de Pradera incompatible")
        self.pieces["soil"] = soil
        stone = assets.image("art/castillo/terreno_fuente_v1.png")
        if stone.get_size() != (2172, 724):
            raise ValueError("Piedra de ruinas incompatible")
        self.pieces["stone"] = stone.subsurface((116, 107, 513, 513))
        self.scaled: dict[tuple, pygame.Surface] = {}
        self.last_scale = None

    def _tile(self, surface, name, rect, tile_height, tile_width=None) -> None:
        if rect.w <= 0 or rect.h <= 0:
            return
        image = self.pieces[name]
        width = tile_width or max(1, round(image.get_width() * tile_height / image.get_height()))
        size = (width, tile_height)
        key = (name, size)
        if key not in self.scaled:
            self.scaled[key] = pygame.transform.scale(image, size)
        previous = surface.get_clip()
        clip = previous.clip(rect)
        if not clip:
            return
        surface.set_clip(clip)
        try:
            left = rect.x + max(0, (clip.left - rect.x) // width) * width
            top = rect.y + max(0, (clip.top - rect.y) // tile_height) * tile_height
            for y in range(top, clip.bottom, tile_height):
                for x in range(left, clip.right, width):
                    surface.blit(self.scaled[key], (x, y))
        finally:
            surface.set_clip(previous)

    def draw(self, surface: pygame.Surface, kind: str, dest: pygame.Rect, scale: float) -> None:
        if self.last_scale != scale:
            self.scaled.clear()
            self.last_scale = scale
        if kind == "stone":
            size = max(1, round(16 * scale))
            self._tile(surface, "stone", dest, size, size)
            return
        if kind == "wood":
            height = min(dest.h, max(1, round(6 * scale)))
            cap = min(dest.w // 2, max(1, round(6 * scale)))
            self._tile(surface, "wood_left", pygame.Rect(dest.x, dest.y, cap, height), height, cap)
            plank_height = min(height, max(1, round(3 * scale)))
            self._tile(
                surface, "wood",
                pygame.Rect(dest.x + cap, dest.y, dest.w - 2 * cap, plank_height), plank_height,
            )
            self._tile(surface, "wood_right",
                       pygame.Rect(dest.right - cap, dest.y, cap, height), height, cap)
            return
        cap = min(dest.w // 2, max(1, round(2 * scale)))
        top = min(dest.h, max(1, round(4 * scale)))
        bottom = min(max(0, dest.h - top), max(1, round(scale)))
        middle = pygame.Rect(dest.x + cap, dest.y + top, dest.w - 2 * cap, dest.h - top - bottom)
        self._tile(surface, "soil", middle, max(1, round(96 * scale)))
        for side, x in (("left", dest.left), ("right", dest.right - cap)):
            self._tile(surface, side, pygame.Rect(x, middle.y, cap, middle.h),
                       max(1, round(16 * scale)), cap)
            self._tile(surface, side + "_top", pygame.Rect(x, dest.y, cap, top), top, cap)
            if bottom:
                self._tile(surface, side + "_bottom",
                           pygame.Rect(x, dest.bottom - bottom, cap, bottom), bottom, cap)
        self._tile(surface, "top", pygame.Rect(middle.x, dest.y, middle.w, top), top)
        if bottom:
            self._tile(surface, "bottom",
                       pygame.Rect(middle.x, dest.bottom - bottom, middle.w, bottom), bottom)
