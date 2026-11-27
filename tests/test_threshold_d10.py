import pygame
import pytest


def test_keyboard_crosses_all_three_phases_without_debug_or_teleports():
    from niveles._15_umbral.herramientas.verify_threshold_route import run
    assert run()[2]>0


def test_drag_distance_is_independent_of_frame_rate():
    from niveles._15_umbral.jefes.threshold_cursor import ThresholdCursor
    from general.entities.entity import Entity
    positions=[]
    for fps in (30,60,120):
        boss=ThresholdCursor();boss.hp=6;boss.activate();boss.state='attack'
        boss.target.x=100;boss.drag_x=100
        for _ in range(round(.4*fps)):boss.update(1/fps,Entity(200,194,10,14),None)
        positions.append(boss.target.x)
    assert positions==[144,144,144]


def test_cursor_warns_before_damage_locks_target_and_all_phases_are_local():
    from niveles._15_umbral.jefes.threshold_cursor import ThresholdCursor
    from general.entities.entity import Entity
    player=Entity(200,194,10,14)
    for hp,phase in ((9,1),(6,2),(3,3)):
        boss=ThresholdCursor();boss.hp=hp;boss.activate()
        assert boss.phase==phase
        boss.update(.65,player,None);target=boss.target.copy()
        player.rect.x+=20;boss.update(.1,player,None)
        assert boss.target==target and boss.damage==0
        boss.update(.5,player,None)
        assert boss.state=='attack' and boss.damage==1
        assert pygame.Rect(16,72,448,136).contains(boss.target)
        boss.update(.7,player,None)
        assert boss.state=='recover' and boss.damage==0
        boss.take_hit(1);boss.flash.stop();boss.take_hit(1)
        assert boss.hp==hp-1


@pytest.mark.parametrize('character,reduced',[('hombre',False),('mujer',True)])
def test_betrayal_precedes_combat_skip_preserves_world_and_retry_does_not_replay(character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['character']=character;game.save['options']['reduce_effects']=reduced
        level=open_level(game,'root');game.scenes.replace(level)
        movie=game.scenes.top
        assert movie.flag=='threshold_v1_betrayal' and not level.cursor.active
        before=level.player.rect.copy()
        for t in (0,3,5.6,8.2,11,13):
            movie.time=t;movie.draw_presentation(pygame.Surface((960,540)))
        assert level.player.rect==before
        movie._finish();assert game.scenes.top is level and level.cursor.active
        level.cursor.hp=2;level.retry()
        assert level.cursor.hp==9 and level.cursor.active and game.scenes.top is level
        clock=level.cursor.clock
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
        level.update(.1);game.scenes.update(.2)
        assert level.cursor.clock==clock
    finally:pygame.quit()


def test_victory_persists_and_cannot_trigger_another_betrayal():
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['flags'].append('threshold_v1_betrayal')
        level=open_level(game,'root');game.scenes.replace(level)
        boss=level.cursor;boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
        assert level.word_done and 'root_done' in game.save['flags']
        level.retry()
        assert level.word_done and not level.enemies and not level.cursor.active
    finally:pygame.quit()
