import pygame
import pytest


def test_ghost_attacks_stay_inside_new_arena_and_pause_does_not_stop_it():
    from niveles._14_youtube.jefes.video_ghost import VideoGhost
    from general.entities.entity import Entity
    from niveles._14_youtube.mapas.video_map import video_map
    boss=VideoGhost();boss.activate()
    player=Entity(500,146,10,14);world=video_map('directo')
    world.video_paused=True;world.video_dt=0
    boss.update(.7,player,world);target=boss.target.copy()
    player.rect.x=740;boss.update(.1,player,world)
    assert boss.target==target and boss.damage==0
    boss.update(.5,player,world)
    assert boss.state=='attack' and boss.damage==1
    assert pygame.Rect(352,64,448,96).contains(boss.target)
    boss.update(.5,player,world)
    assert boss.state=='listen' and boss.damage==0
    assert not boss.mute((boss.audible_tab+1)%3)
    assert boss.mute(boss.audible_tab)
    boss.take_hit(1);boss.take_hit(1)
    assert boss.hp==boss.max_hp-1


def test_route_exit_starts_boss_movie_and_skip_starts_arena_without_completion():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS
    game=Game()
    try:
        game.save['flags']+=list(FLAGS.values())+['video_v3_movie_entry']
        level=open_level(game,'youtube');game.scenes.replace(level)
        level._go('desktop')
        movie=game.scenes.top
        assert movie.mode=='boss' and 'youtube_done' not in game.save['flags']
        before=level.player.rect.copy();movie.update(.4)
        assert level.player.rect==before
        movie._finish()
        assert game.scenes.top is level and level.ghost.active
        assert not level._switch_tab('archivo')
        assert level.ghost.rect.bottom==160
        assert level.tilemap.tiles_in('platforms',pygame.Rect(352,160,448,1))
    finally:pygame.quit()


@pytest.mark.parametrize('character,reduced',[('hombre',False),('mujer',True)])
def test_movies_skip_without_advancing_world_and_cleanup_channels(character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['character']=character;game.save['options']['reduce_effects']=reduced
        game.audio.enabled=False
        level=open_level(game,'youtube');game.scenes.replace(level)
        movie=game.scenes.top
        assert movie.mode=='entry'
        before=(level.player.rect.copy(),level.playback.time)
        for time in (0,2.7,5.4,8):
            movie.time=time;movie.draw_presentation(pygame.Surface((960,540)))
        assert before==(level.player.rect,level.playback.time)
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
        movie.update(.01)
        assert game.scenes.top is level and movie.finished and not movie.channels
        assert 'video_v3_movie_entry' in game.save['flags']
    finally:pygame.quit()


def test_keyboard_wins_without_debug_and_retry_restores_a_fresh_duel():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS
    from niveles._14_youtube.herramientas.verify_video_boss import fight
    game=Game()
    try:
        game.save['flags']+=list(FLAGS.values())+['video_v3_movie_entry','video_v3_movie_boss']
        level=open_level(game,'youtube');game.scenes.replace(level);level._go('desktop')
        level.ghost.hp=1;level.retry()
        assert level.in_video_arena and level.ghost.hp==3
        ticks,hp=fight(game,level)
        assert hp>0 and ticks<3600 and not any(game.debug.values())
        assert 'video_v3_movie_defeat' in game.save['flags']
    finally:pygame.quit()


def test_defeat_movie_and_reload_preserve_completion_without_replaying_intro():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS
    game=Game()
    try:
        game.save['flags']+=list(FLAGS.values())+['video_v3_movie_entry','video_v3_movie_boss']
        level=open_level(game,'youtube');game.scenes.replace(level)
        level._go('desktop');boss=level.ghost
        boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
        movie=game.scenes.top
        assert movie.mode=='defeat' and 'youtube_done' not in game.save['flags']
        for reduced in (False,True):
            game.save['options']['reduce_effects']=reduced
            for time in (0,2.7,5.5,8):
                movie.time=time;movie.draw_presentation(pygame.Surface((960,540)))
        movie._finish()
        assert 'youtube_done' in game.save['flags'] and not level.in_video_arena
        loaded=open_level(game,'youtube');game.scenes.replace(loaded)
        assert game.scenes.top is loaded and loaded.ghost is None
    finally:pygame.quit()
