import pygame
import pytest
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene
from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene


@pytest.mark.parametrize('reduced',[False,True])
@pytest.mark.parametrize('character',['hombre','mujer'])
def test_intro_freezes_world_renders_actions_and_resumes_once(reduced,character):
    game=Game();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    level=RecycleScene(game);game.scenes.push(level);level.word_done=True
    level.player.rect.midbottom=(164*16+20,224);level.player.pos.update(level.player.rect.topleft)
    assert level._arena()
    scene=game.scenes.top;boss=level.bosses[0]
    assert isinstance(scene,RecycleBossIntroScene) and not boss.active
    before=(level.player.rect.copy(),boss.rect.copy(),boss.hp)
    images=[]
    for time in (1,2.7,4.8,6.8,8.7,10):
        scene.time=time;image=pygame.Surface((960,540));scene.draw_presentation(image)
        images.append(pygame.image.tobytes(image,'RGB'))
    assert len(set(images))==6 and before==(level.player.rect,boss.rect,boss.hp)
    scene._finish();scene._finish()
    assert game.scenes.top is level and boss.active
    assert game.save['flags'].count(scene.ENTRY_FLAG)==1
    boss.active=False;assert not level._arena() and game.scenes.top is level
    pygame.quit()


def test_large_timestep_plays_each_cue_once_and_skip_releases_channels(monkeypatch):
    game=Game();level=RecycleScene(game);game.scenes.push(level)
    scene=RecycleBossIntroScene(game,level,level.bosses[0]);game.scenes.push(scene)
    played=[];monkeypatch.setattr(scene,'_play',played.append)
    game.input.update([]);scene.update(9);scene.update(.1)
    assert played==list(scene.SOUNDS)
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert scene.finished and not scene.channels and game.scenes.top is level
    pygame.quit()
