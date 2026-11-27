import pygame
from general.core.game import Game
from general.scenes.levels import open_level


def test_seal_completion_is_visual_only_and_retry_preserves_progress():
    game=Game()
    try:
        game.save['flags'] += ['missing_entry_cinematic','missing_intro']
        level=open_level(game,'missing');game.scenes.replace(level)
        level.time=2.0
        level._complete_node()
        assert level.seal_bursts=={0:2.0}
        assert level.stage==1 and 'missing_node_0' in game.save['flags']
        level.retry()
        assert level.stage==1 and not level.seal_bursts
        from general.world.campaign_art import CampaignArt
        art=CampaignArt(game.assets,game.save['character'])
        canvas=pygame.Surface((240,160))
        dest=pygame.Rect(90,70,32,32)
        states=[]
        for stage,echo in ((0,None),(0,(level.player.rect.copy(),level.time+4)),(1,None)):
            level.stage=stage;level.echo=echo
            canvas.fill('#182337')
            art.draw_seal(canvas,dest,0,level,2)
            states.append(pygame.image.tobytes(canvas,'RGB'))
        assert len(set(states))==3
    finally:pygame.quit()
