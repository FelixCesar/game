import pygame
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene


def test_purge_warns_before_damage_and_can_be_jumped():
    game=Game();level=RecycleScene(game);rect,offset=level.purge_lanes[0]
    assert len(level.purge_lanes)==3
    assert not any(rect.colliderect(a.rect) for rect,_ in level.purge_lanes for a in level.archives)
    level.player.rect.midbottom=(rect.centerx,224);hp=level.player.hp
    for time,expected in ((1.9,'safe'),(2.0,'warn'),(2.89,'warn')):
        level.time=time;assert level.purge_phase(offset)==expected
        level._hazards();assert level.player.hp==hp
    level.time=3.1;assert level.purge_phase(offset)=='active'
    level.player.rect.bottom=rect.top;level._hazards();assert level.player.hp==hp
    level.player.rect.bottom=224;level._hazards();assert level.player.hp==hp-1
    level._hazards();assert level.player.hp==hp-1
    level.time=3.6;assert level.purge_phase(offset)=='safe'
    pygame.quit()


def test_purge_keeps_clear_warning_with_reduced_effects_and_freezes_in_pause():
    game=Game();game.save['flags']=['desktop_intro'];game.save['options']['reduce_effects']=True
    level=RecycleScene(game);game.scenes.push(level);lane,offset=level.purge_lanes[0]
    level.player.rect.x=lane.x-90;level.player.pos.update(level.player.rect.topleft)
    level.camera.update(level.player.rect,0,snap=True)
    frames=[]
    for time in (1,2.3,3.1):
        level.time=time;level.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert len(set(frames))==3
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(.01);before=level.time
    game.input.update([]);game.scenes.update(5)
    assert level.time==before
    pygame.quit()
