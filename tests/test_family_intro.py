import pygame
import pytest

from general.core.game import Game
from general.scenes.campaign_scene import CampaignScene

# Montaje anterior conservado como referencia hasta D06.
open_level=CampaignScene


@pytest.mark.parametrize('reduced', [False, True])
@pytest.mark.parametrize('character', ['hombre', 'mujer'])
def test_family_intro_freezes_world_draws_shots_and_skip_starts_fight_once(reduced, character):
    from niveles._13_whatsapp.cinematicas.family_intro_scene import FamilyIntroScene
    game = Game()
    try:
        game.save['options']['reduce_effects'] = reduced
        game.save['character'] = character
        game.save['flags'] = ['whatsapp_intro', *(f'whatsapp_node_{i}' for i in range(4))]
        level = open_level(game, 'whatsapp')
        game.scenes.replace(level)
        level.player.rect.topleft = (2520,274)
        level.player.pos.update(level.player.rect.topleft)
        level.update(1/60)
        scene = game.scenes.top
        assert isinstance(scene, FamilyIntroScene)
        boss = level.bosses[0]
        assert not boss.active
        before = level.time, level.player.rect.copy(), boss.hp
        for at in (1, 3.2, 5.7, 8.5):
            scene.time = at
            assert scene.draw_presentation(game.presentation)
        assert before == (level.time, level.player.rect, boss.hp)
        game.input._pressed = {'pause'}
        scene.update(1/60)
        assert game.scenes.top is level and boss.active
        assert FamilyIntroScene.ENTRY_FLAG in game.save['flags']
        scene._finish()
        assert game.scenes.top is level
        level.retry()
        level.player.rect.topleft = (2520,274)
        level.player.pos.update(level.player.rect.topleft)
        game.input._pressed.clear()
        level.update(1/60)
        assert game.scenes.top is level and level.bosses[0].active
    finally:
        pygame.quit()


def test_normal_finish_crosses_all_cues_once_with_audio_disabled(monkeypatch):
    from niveles._13_whatsapp.cinematicas.family_intro_scene import FamilyIntroScene
    game = Game()
    try:
        game.audio.enabled = False
        game.save['flags'] = ['whatsapp_intro', *(f'whatsapp_node_{i}' for i in range(4))]
        level = open_level(game, 'whatsapp')
        game.scenes.replace(level)
        level.player.rect.topleft = (2520,274)
        level.player.pos.update(level.player.rect.topleft)
        level.update(1/60)
        scene = game.scenes.top
        played = []
        monkeypatch.setattr(scene, '_play', played.append)
        scene.update(scene.duration)
        scene.update(1)
        assert played == [name for _,name in scene.ENTRY_CUES]
        assert scene.finished and level.bosses[0].active and game.scenes.top is level
        assert not scene.channels
    finally:
        pygame.quit()
