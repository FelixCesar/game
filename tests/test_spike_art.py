import pygame

import settings as s
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from general.world.spike_art import SpikeArt


def test_spikes_have_transparent_gaps_and_stay_inside_hazard():
    game = Game()
    art = SpikeArt(game.assets)
    surface = pygame.Surface((150, 150), pygame.SRCALPHA)
    dest = pygame.Rect(30, 30, 96, 96)
    art.draw(surface, dest)
    assert dest.contains(surface.get_bounding_rect())
    count = pygame.mask.from_surface(surface).count()
    assert dest.w * dest.h * .25 < count < dest.w * dest.h * .85
    assert len(art.scaled) == 1
    pygame.quit()


def test_spike_presentation_preserves_hazard_locations_and_contact_damage():
    game = Game()
    level = LevelScene(game, 'level1')
    entire = pygame.Rect(0, 0, level.tilemap.width, level.tilemap.height)
    hazards = level.tilemap.tiles_in('hazards', entire)
    assert hazards
    before = tuple(tuple(row) for row in level.tilemap.layers['hazards'])
    level.player.rect.center = hazards[0].center
    health = level.player.hp
    level._hazards()
    assert level.player.hp == health - s.PELIGRO_DANO
    assert level.draw_presentation(game.presentation)
    assert tuple(tuple(row) for row in level.tilemap.layers['hazards']) == before
    pygame.quit()


def test_fallback_draws_spikes_instead_of_red_squares():
    game = Game()
    level = LevelScene(game, 'level1')
    area = pygame.Rect(0, 0, level.tilemap.width, level.tilemap.height)
    tile = level.tilemap.tiles_in('hazards', area)[0]
    surface = pygame.Surface((16, 16), pygame.SRCALPHA)
    level.tilemap.draw(surface, tile.topleft, ('hazards',))
    assert 0 < pygame.mask.from_surface(surface).count() < 16 * 16
    colors = pygame.surfarray.array3d(surface)
    assert not ((colors == (192, 32, 32)).all(axis=2)).any()
    pygame.quit()
