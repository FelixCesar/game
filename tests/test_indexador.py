import pygame
import pytest
from types import SimpleNamespace


def test_only_orphan_route_exposes_core_and_one_hit_per_opening():
    from niveles._12_explorador.jefes.indexador import Indexador
    boss = Indexador(100, 200, {})
    player = SimpleNamespace(rect=pygame.Rect(0, 200, 10, 18))
    boss.activate()
    assert not boss.can_be_hit(player)
    assert boss.redirect(140, orphan=False)
    boss.update(1.3, player, None)
    boss.update(1, player, None)
    assert boss.state == 'recover' and not boss.can_be_hit(player)
    boss.update(1, player, None)
    assert boss.redirect(160, orphan=True)
    boss.update(1.3, player, None)
    boss.update(1, player, None)
    assert boss.state == 'exposed' and boss.can_be_hit(player)
    boss.take_hit(1)
    assert boss.hp == 2 and not boss.can_be_hit(player)
    boss.take_hit(1)
    assert boss.hp == 2


def test_redirect_is_locked_after_telegraph_and_inactive_boss_is_frozen():
    from niveles._12_explorador.jefes.indexador import Indexador
    boss = Indexador(100, 200, {})
    boss.update(10, None, None)
    assert boss.state == 'idle' and boss.time == 0
    boss.activate()
    assert boss.redirect(200, orphan=True)
    boss.update(1.3, None, None)
    assert not boss.redirect(0, orphan=False)
    assert boss.target_x == 200


@pytest.mark.parametrize('mode', ['entry','discovery','defeat'])
@pytest.mark.parametrize('character,reduced', [('hombre',False),('mujer',True)])
def test_movie_freezes_world_stops_channels_and_commits_once(mode,character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._12_explorador.cinematicas.explorer_cinematic_scene import ExplorerCinematicScene
    game=Game()
    try:
        game.save['character']=character
        game.save['flags']=['explorer_v3_movie_entry']
        game.save['options']['reduce_effects']=reduced
        level=open_level(game,'explorer')
        game.scenes.replace(level)
        movie=ExplorerCinematicScene(game,level,mode)
        game.scenes.push(movie)
        before=(level.time,level.player.rect.copy(),level.player.hp)
        played=[]
        movie._play=played.append
        for _ in range(7):
            game.input._pressed=set()
            game.scenes.update(1)
            assert movie.draw_presentation(game.presentation)
        assert before==(level.time,level.player.rect,level.player.hp)
        assert played==[name for at,name in movie.cues if at<=7]
        game.input._pressed={'pause'}
        movie.update(.01)
        assert game.scenes.top is level and not movie.channels
        movie._finish()
        assert game.save['flags'].count(movie.flag)==1
        if mode=='discovery':
            assert level.indexador and not level.word_done
            level.retry()
            assert level.indexador and not level.word_done
        if mode=='defeat':
            assert level.word_done and level.BOSS_FLAG in game.save['flags']
    finally:
        pygame.quit()
