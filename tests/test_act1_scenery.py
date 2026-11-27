import pygame
import pytest
from general.core.game import Game
from general.scenes.levels import open_level
from general.world.act1_scenery import Act1Scenery


@pytest.mark.parametrize('level_id',['missing','sandbox'])
def test_scenery_moves_only_with_game_time_and_respects_reduced_effects(level_id):
    game=Game()
    try:
        game.save['flags'] += [level_id+'_entry_cinematic',level_id+'_intro']
        level=open_level(game,level_id);game.scenes.replace(level)
        art=Act1Scenery(game.assets)
        surface=pygame.Surface((960,540),pygame.SRCALPHA)
        before=[row[:] for row in level.tilemap.layers['solid']]
        def render(time,reduced):
            surface.fill((0,0,0,0))
            art.draw(surface,level_id,(0,0),level.tilemap.width,time,reduced)
            return pygame.image.tobytes(surface,'RGBA')
        first=render(0,False)
        assert first!=render(.8,False)
        assert first==render(0,False)
        assert render(0,True)==render(10,True)
        assert level.tilemap.layers['solid']==before
        bounds=surface.get_bounding_rect()
        assert bounds.top>=57*2 and bounds.bottom<190*2
        surface.fill((0,0,0,0))
        art.draw(surface,'explorer',(0,0),level.tilemap.width,1,False)
        assert surface.get_bounding_rect().w==0
    finally:pygame.quit()
