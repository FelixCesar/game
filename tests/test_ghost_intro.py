import pygame
import pytest
from general.core.game import Game
from general.scenes.campaign_scene import CampaignScene
open_level=CampaignScene  # Montaje anterior, conservado como referencia para D09.


@pytest.mark.parametrize('reduced,character', [(False,'hombre'), (True,'mujer')])
def test_ghost_intro_freezes_world_and_skip_does_not_repeat(reduced, character):
    from niveles._14_youtube.cinematicas.ghost_intro_scene import GhostIntroScene
    game = Game()
    try:
        game.save['character'] = character
        game.save['options']['reduce_effects'] = reduced
        game.save['flags'] = ['youtube_intro', *(f'youtube_node_{i}' for i in range(4))]
        level = open_level(game,'youtube')
        game.scenes.replace(level)
        level.player.rect.topleft = (2520,274)
        level.player.pos.update(level.player.rect.topleft)
        level.update(1/60)
        scene = game.scenes.top
        assert isinstance(scene,GhostIntroScene) and not level.bosses[0].active
        before = level.time, level.player.rect.copy(), level.bosses[0].hp
        for at in (1,3.5,6.5,9):
            scene.time = at
            assert scene.draw_presentation(game.presentation)
        assert before == (level.time,level.player.rect,level.bosses[0].hp)
        game.input._pressed = {'pause'}
        scene.update(.01)
        assert game.scenes.top is level and level.bosses[0].active
        assert scene.ENTRY_FLAG in game.save['flags'] and not scene.channels
        level.retry()
        level.player.rect.topleft = (2520,274)
        level.player.pos.update(level.player.rect.topleft)
        game.input._pressed.clear()
        level.update(1/60)
        assert game.scenes.top is level and level.bosses[0].active
    finally:
        pygame.quit()


def test_normal_finish_emits_cues_once_without_audio(monkeypatch):
    from niveles._14_youtube.cinematicas.ghost_intro_scene import GhostIntroScene
    game = Game()
    try:
        game.audio.enabled = False
        game.save['flags'] = ['youtube_intro', *(f'youtube_node_{i}' for i in range(4))]
        level = open_level(game,'youtube')
        game.scenes.replace(level)
        level.player.rect.topleft = (2520,274)
        level.player.pos.update(level.player.rect.topleft)
        level.update(1/60)
        scene = game.scenes.top
        assert isinstance(scene,GhostIntroScene)
        cues = []
        monkeypatch.setattr(scene,'_play',cues.append)
        scene.update(scene.duration)
        scene.update(1)
        assert cues == [name for _,name in scene.ENTRY_CUES]
        assert game.scenes.top is level and level.bosses[0].active
        assert not scene.channels
    finally:
        pygame.quit()
