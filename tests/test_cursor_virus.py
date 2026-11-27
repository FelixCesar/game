import pygame
import pytest


def test_virus_frames_keep_the_core_at_the_same_gameplay_anchor():
    from general.core.assets import Assets
    from niveles._15_umbral.arte.cursor_virus_art import CursorVirusArt
    pygame.init();pygame.display.set_mode((1,1))
    try:
        art=CursorVirusArt(Assets());surface=pygame.Surface((480,270),pygame.SRCALPHA)
        assert len(art.frames)==8
        source=art.frames[2][0];before=pygame.image.tobytes(source,'RGBA')
        for i in range(8):
            rect=art.draw(surface,i,(240,180),180)
            assert rect.collidepoint((240,180))
        for facing in (-1,1):
            surface.fill((0,0,0,0));art.draw(surface,6,(240,180),180,facing=facing)
            gold=sum(1 for x in range(232,249) for y in range(172,189)
                     if (lambda c:c.r>170 and c.g>120 and c.b<120)(surface.get_at((x,y))))
            assert gold>3
        assert pygame.image.tobytes(source,'RGBA')==before
        assert len(art.cache)<=9
    finally:pygame.quit()


def test_innocent_disguise_is_kept_until_the_revelation_and_skip_stops_audio(monkeypatch):
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        level=open_level(game,'root');game.scenes.replace(level);movie=game.scenes.top
        virus=level.threshold_art.virus;calls=[];original=virus.draw
        def record(*args,**kwargs):
            calls.append(args[1]);return original(*args,**kwargs)
        monkeypatch.setattr(virus,'draw',record)
        surface=pygame.Surface((960,540))
        for time in (0,3,5.6,8.1):movie.time=time;movie.draw_presentation(surface)
        assert not calls
        movie.time=10.5;movie.draw_presentation(surface)
        assert calls==[1]
        class Channel:
            stopped=False
            def stop(self):self.stopped=True
            def set_volume(self,value):self.volume=value
        channel=Channel();movie.channels.append(channel)
        game.audio.enabled=False
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
        movie.update(.01)
        assert channel.stopped and channel.volume==1 and not movie.channels
        assert level.cursor.active and game.scenes.top is level
    finally:pygame.quit()


@pytest.mark.parametrize('character,reduced',[('hombre',False),('mujer',True)])
def test_reveal_has_distinct_poses_and_keeps_world_frozen(character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        game.save['options']['reduce_effects']=reduced
        game.save['character']=character
        level=open_level(game,'root');game.scenes.replace(level);movie=game.scenes.top
        assert movie.duration>=18
        assert movie.transformation_pose(8.3)==0
        assert movie.transformation_pose(10.5)==1
        assert movie.transformation_pose(13)==2
        before=(level.player.rect.copy(),level.cursor.rect.copy(),level.cursor.hp)
        pictures=[]
        for time in (8.3,10.5,13,15.5,17):
            movie.time=time;surface=pygame.Surface((960,540));movie.draw_presentation(surface)
            pictures.append(pygame.image.tobytes(surface,'RGB'))
        assert len(set(pictures[:3]))==3
        assert pictures[-1]!=pictures[-2]
        assert len(set(pictures))==(4 if reduced else 5)
        assert before==(level.player.rect,level.cursor.rect,level.cursor.hp)
        movie._finish()
        assert level.cursor.active
        level.draw_presentation(pygame.Surface((960,540)))
        level.retry()
        assert game.scenes.top is level and level.cursor.active and level.cursor.hp==9
    finally:pygame.quit()
