import pygame

from general.fx.digital_corruption import draw_signal_patch, signal_patch
from general.fx.world_corruption import draw_background_corruption


def test_signal_has_rgb_noise_transparent_gaps_and_bounded_cache():
    patch = signal_patch(3, 0)
    colors = {tuple(color)[:3] for color in pygame.surfarray.array3d(patch).reshape(-1, 3)}
    assert (255, 24, 78) in colors and (57, 255, 20) in colors and (24, 85, 255) in colors
    coverage = pygame.mask.from_surface(patch).count()
    assert 0 < coverage < patch.get_width() * patch.get_height() * .8
    before = pygame.image.tobytes(patch, 'RGBA')
    surface = pygame.Surface((160, 90), pygame.SRCALPHA)
    draw_signal_patch(surface, pygame.Rect(20, 20, 80, 30), 3, 0)
    assert pygame.image.tobytes(patch, 'RGBA') == before
    assert pygame.Rect(20, 20, 80, 30).contains(surface.get_bounding_rect())
    assert signal_patch.cache_info().maxsize == 48


def test_reduced_signal_stays_static_but_normal_signal_changes():
    for reduced in (False, True):
        frames = []
        for time in (0, .3):
            surface = pygame.Surface((480, 270))
            surface.fill('#112233')
            draw_background_corruption(surface, 'level2', 1920,
                                       pygame.Rect(1440, 0, 480, 270), time, reduced)
            frames.append(pygame.image.tobytes(surface, 'RGB'))
        assert (frames[0] == frames[1]) == reduced
