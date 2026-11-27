import pygame
import pytest
from general.core.game import Game
from general.scenes.levels import open_level
from niveles._03_mazmorra.enemigos.seal_warden import SealWarden
from niveles._04_bastidores.enemigos.eraser_drone import EraserDrone


@pytest.mark.parametrize('level_id,kind',[('missing',SealWarden),('sandbox',EraserDrone)])
def test_defeat_is_visual_only_expires_and_retry_clears_it(level_id,kind):
    game=Game()
    try:
        game.save['flags'] += [level_id+'_entry_cinematic',level_id+'_intro']
        level=open_level(game,level_id);game.scenes.replace(level)
        enemy=next(e for e in level.enemies if isinstance(e,kind))
        enemy.take_hit(enemy.hp)
        level._combat(0)
        assert enemy not in level.enemies
        assert len(level.act1_defeats)==1
        assert level.act1_defeats[0][0] is enemy
        level._combat(.2)
        assert 0<level.act1_defeats[0][1]<level.ACT1_DEFEAT_TIME
        level.draw_presentation(game.presentation)
        from general.scenes.pause_scene import PauseScene
        game.scenes.push(PauseScene(game,level))
        before=level.act1_defeats[0][1]
        level.update(1)
        assert level.act1_defeats[0][1]==before
        game.scenes.pop()
        level._combat(1)
        assert not level.act1_defeats
        level.act1_defeats.append((enemy,.5))
        level.retry()
        assert not level.act1_defeats
    finally:pygame.quit()


def test_hurt_and_defeat_have_distinct_images_without_moving_collision():
    from general.world.act1_enemy_art import Act1EnemyArt
    game=Game()
    try:
        art=Act1EnemyArt(game.assets)
        for enemy in (SealWarden(60,60,{}),EraserDrone(60,60,{})):
            canvas=pygame.Surface((400,300),pygame.SRCALPHA)
            rect=enemy.rect.copy()
            art.draw(canvas,enemy,(0,0),3,False)
            normal=pygame.image.tobytes(canvas,'RGBA')
            enemy.take_hit(1)
            canvas.fill((0,0,0,0));art.draw(canvas,enemy,(0,0),3,False)
            assert pygame.image.tobytes(canvas,'RGBA')!=normal
            frames=[]
            for progress in (0,.3,.7,1):
                canvas.fill((0,0,0,0))
                art.draw_defeat(canvas,enemy,progress,(0,0),3,False)
                frames.append(pygame.image.tobytes(canvas,'RGBA'))
            assert len(set(frames))==4
            assert not canvas.get_bounding_rect().width
            assert enemy.rect==rect
    finally:pygame.quit()
