import pygame
import pytest


@pytest.mark.parametrize('character,reduced',[('hombre',False),('mujer',True)])
def test_victory_runs_return_before_credits_and_records_home_only_when_finished(character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    from general.scenes.credits_scene import CreditsScene
    game=Game()
    try:
        game.save['character']=character;game.save['options']['reduce_effects']=reduced
        game.save['flags'].append('threshold_v1_betrayal')
        level=open_level(game,'root');game.scenes.replace(level)
        boss=level.cursor;boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
        movie=game.scenes.top
        assert movie.flag=='threshold_v1_home' and 'home' not in game.save['endings']
        before=(level.player.rect.copy(),level.cursor.rect.copy(),level.player.hp)
        for time in (0,3.5,7,9.5,12.5,15.5,19):
            movie.time=time;movie.draw_presentation(pygame.Surface((960,540)))
        assert before==(level.player.rect,level.cursor.rect,level.player.hp)
        movie._finish()
        assert isinstance(game.scenes.top,CreditsScene)
        assert game.save['endings']==['home'] and game.save['level']=='desktop'
        flags=list(game.save['flags']);movie._finish();assert game.save['flags']==flags
    finally:pygame.quit()


def test_pending_return_resumes_after_restart_and_completed_return_does_not_replay():
    from general.core import save
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['flags']+=['root_done','threshold_v1_betrayal']
        level=open_level(game,'root');game.scenes.replace(level)
        assert game.scenes.top.flag=='threshold_v1_home' and not level.enemies
        game.save=save.load()
        assert 'root_done' in game.save['flags'] and 'home' not in game.save['endings']
        game.scenes.top._finish()
        game.save=save.load()
        level=open_level(game,'root');game.scenes.replace(level)
        assert game.scenes.top is level and level.word_done
    finally:pygame.quit()


@pytest.mark.parametrize('time',[0,10,19])
def test_skipping_return_records_one_ending_and_cleans_audio(time):
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['flags']+=['root_done','threshold_v1_betrayal']
        level=open_level(game,'root');game.scenes.replace(level);movie=game.scenes.top
        game.audio.enabled=False;movie.time=time
        class Channel:
            stopped=False
            def stop(self):self.stopped=True
            def set_volume(self,value):self.volume=value
        channel=Channel();movie.channels.append(channel)
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
        movie.update(.01);movie._finish()
        assert channel.stopped and channel.volume==1 and not movie.channels
        assert game.save['endings']==['home']
        assert game.save['flags'].count('threshold_v1_home')==1
    finally:pygame.quit()


def test_legacy_home_save_is_not_forced_to_replay_the_new_ending():
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['flags'].append('root_done');game.save['endings'].append('home')
        level=open_level(game,'root');game.scenes.replace(level)
        assert game.scenes.top is level and not level.enemies
    finally:pygame.quit()


def test_real_body_is_visible_only_outside_monitor_during_crossing():
    from general.core.game import Game
    from niveles._16_regreso.arte.homecoming_actor import HomecomingActor
    game=Game()
    try:
        art=HomecomingActor(game.assets);surface=pygame.Surface((960,540),pygame.SRCALPHA)
        screen=pygame.Rect(146,64,188,97)
        art.cross(surface,.35,screen)
        inside=surface.subsurface(pygame.Rect(*(v*2 for v in screen)))
        assert not inside.get_bounding_rect().w
        assert surface.get_bounding_rect().w>0
        assert len(art.frames)==4
    finally:pygame.quit()
