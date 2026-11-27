import pygame
import pytest
from general.core.game import Game
from general.scenes.levels import open_level
from general.scenes.backstage_cinematic_scene import BackstageCinematicScene


@pytest.mark.parametrize('mode', ['missing','sandbox','exit'])
@pytest.mark.parametrize('reduced', [False,True])
def test_act1_story_freezes_world_skip_and_normal_finish(mode,reduced):
    game = Game()
    try:
        game.save['options']['reduce_effects'] = reduced
        game.save['flags'] = ['missing_entry_cinematic','sandbox_entry_cinematic']
        level = open_level(game,'missing' if mode=='missing' else 'sandbox')
        game.scenes.replace(level)
        if mode=='exit':level.word_done = True
        scene = BackstageCinematicScene(game,level,mode)
        game.scenes.push(scene)
        before = level.player.rect.copy(),level.time
        for at in (1,3.4,6.5):
            scene.time = at
            assert scene.draw_presentation(game.presentation)
        assert before == (level.player.rect,level.time)
        if reduced:
            game.input._pressed = {'pause'}
            scene.update(.01)
        else:
            scene.time = 0
            scene.update(scene.duration)
        assert scene.finished and not scene.channels and scene.flag in game.save['flags']
        if mode=='exit':
            from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
            assert isinstance(game.scenes.top,CrashScene) and 'sandbox_done' in game.save['flags']
        else:assert game.scenes.top is level
    finally:
        pygame.quit()
