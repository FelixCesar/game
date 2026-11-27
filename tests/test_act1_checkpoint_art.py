import pygame
import pytest
from general.core.game import Game
from general.scenes.levels import open_level
from general.world.campaign_art import CampaignArt


@pytest.mark.parametrize('name',['missing','sandbox'])
def test_checkpoint_activation_visual_keeps_respawn_and_clears_on_retry(name):
    game=Game()
    try:
        game.save['flags'] += [name+'_entry_cinematic',name+'_intro']
        level=open_level(game,name);game.scenes.replace(level)
        cp=level.checkpoints[0]
        art=CampaignArt(game.assets,game.save['character'])
        canvas=pygame.Surface((400,250),pygame.SRCALPHA)
        dest=pygame.Rect(150,125,32,32)
        art.draw_checkpoint(canvas,dest,cp,level,2)
        before=pygame.image.tobytes(canvas,'RGBA')
        level.time=2
        level._activate(cp)
        assert level.checkpoint_flash==(cp.rect.centerx,2)
        assert cp.active and tuple(level.player.spawn)==cp.respawn_point
        canvas.fill((0,0,0,0));art.draw_checkpoint(canvas,dest,cp,level,2)
        assert before!=pygame.image.tobytes(canvas,'RGBA')
        level.retry()
        assert level.checkpoint_flash is None
    finally:pygame.quit()
