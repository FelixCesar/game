import pygame
import pytest
from general.core.game import Game
from general.core import save
from general.scenes.level_scene import LevelScene
from niveles._02_castillo.cinematicas.clip_discovery_scene import ClipDiscoveryScene


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
def test_discovery_freezes_castle_and_skip_keeps_clip(character,reduced):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    level=LevelScene(game,'level2');game.scenes.push(level)
    level._fire('unlock_clip')
    scene=game.scenes.top
    assert isinstance(scene,ClipDiscoveryScene)
    before=level.player.rect.copy(),level.player.hp,level.time,level.player.stability.value,[e.rect.copy() for e in level.enemies]
    for time in (.5,2.5,4.5,6.5,8.5,11):
        scene.time=time;assert scene.draw_presentation(game.presentation)
    assert before==(level.player.rect,level.player.hp,level.time,level.player.stability.value,[e.rect for e in level.enemies])
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert game.scenes.top is level and level.player.glitch.name=='clip'
    assert save.load()['glitches'].count('clip')==1
    assert save.load()['flags'].count(scene.ENTRY_FLAG)==1
    assert not scene.channels
    level._fire('unlock_clip');assert game.scenes.top is level
    level.retry();level._fire('unlock_clip');assert game.scenes.top is level
    pygame.quit()


def test_discovery_large_dt_has_unique_cues_and_returns_same_level(monkeypatch):
    game=Game();game.audio.enabled=False
    level=LevelScene(game,'level2');game.scenes.push(level);level._fire('unlock_clip')
    scene=game.scenes.top;cues=[];monkeypatch.setattr(scene,'_play',cues.append)
    scene.update(scene.duration);scene.update(1)
    assert cues==[name for _,name in scene.ENTRY_CUES]
    assert game.scenes.top is level and level.time==0
    pygame.quit()


def test_existing_clip_save_does_not_start_movie():
    game=Game();game.save['glitches']=['clip']
    level=LevelScene(game,'level2');game.scenes.push(level);level._fire('unlock_clip')
    assert game.scenes.top is level
    pygame.quit()


def test_wall_occludes_fingers_but_keeps_forearm_outside():
    game=Game();level=LevelScene(game,'level2');game.scenes.push(level);level._fire('unlock_clip')
    scene=game.scenes.top;scene.time=5.5
    background=scene._layers(game.presentation.get_size())[0]
    surface=background.copy();stone,inside=scene._hand(surface,background)
    assert inside==1
    interior=stone.inflate(-12,-12)
    assert pygame.image.tobytes(surface.subsurface(interior),'RGB')==pygame.image.tobytes(background.subsurface(interior),'RGB')
    forearm=pygame.Rect(stone.left,stone.bottom+6,stone.w,100).clip(surface.get_rect())
    assert pygame.image.tobytes(surface.subsurface(forearm),'RGB')!=pygame.image.tobytes(background.subsurface(forearm),'RGB')
    pygame.quit()


def test_reduced_contact_pose_is_stable():
    game=Game();game.save['options']['reduce_effects']=True
    level=LevelScene(game,'level2');scene=ClipDiscoveryScene(game,level)
    images=[]
    for time in (5.3,5.5):
        scene.time=time;scene.draw_presentation(game.presentation);images.append(pygame.image.tobytes(game.presentation,'RGB'))
    assert images[0]==images[1]
    pygame.quit()


def test_actual_trigger_stops_level_clock_when_movie_opens():
    game=Game();level=LevelScene(game,'level2');game.scenes.push(level)
    trigger=next(t for t in level.triggers if t.event=='unlock_clip')
    level.player.rect.center=trigger.rect.center;level.player.pos.update(level.player.rect.topleft)
    game.input.update([]);game.scenes.update(1/60)
    assert isinstance(game.scenes.top,ClipDiscoveryScene)
    assert level.time==0
    pygame.quit()
