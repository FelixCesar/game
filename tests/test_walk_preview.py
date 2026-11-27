"""Las animaciones de producción conservan el detalle de las fuentes elegidas."""

import pygame

from preview_caminar import CELL, load_walk


def test_walk_sources_keep_pixels_and_stable_feet() -> None:
    for name in ("hombre", "mujer"):
        animation, source, frames = load_walk(name)
        assert len(animation.frames) == 6
        for actual, data in zip(animation.frames, frames, strict=True):
            x, y, width, height = data["box"]
            pivot_x, base = data["pivot"]
            target = (CELL // 2 + x - pivot_x, CELL + y - base)
            assert actual.get_size() == (CELL, CELL)
            assert target[0] >= 0 and target[1] >= 0
            assert target[0] + width <= CELL
            assert target[1] + height == CELL
            expected = source.subsurface((x, y, width, height))
            rendered = actual.subsurface((*target, width, height))
            assert pygame.image.tobytes(rendered, "RGBA") == pygame.image.tobytes(expected, "RGBA")
        first = pygame.image.tobytes(animation.frame, "RGBA")
        animation.update(0.11)
        assert pygame.image.tobytes(animation.frame, "RGBA") != first
        animation.update(0.5)
        assert pygame.image.tobytes(animation.frame, "RGBA") == first
