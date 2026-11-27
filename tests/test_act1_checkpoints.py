"""Checkpoints de ambos protagonistas en mapas reales, sin ayudas debug."""

import pygame
import pytest

import settings as s
from general.core import save
from general.core.game import Game
from general.scenes.level_scene import LevelScene


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('level_id', ('level1', 'level2'))
def test_act1_checkpoint_heals_saves_choice_and_retries_at_same_place(character, level_id):
    game = Game()
    game.save['character'] = character
    level = LevelScene(game, level_id)
    assert not any(game.debug.values())
    for index in range(len(level.checkpoints)):
        checkpoint = level.checkpoints[index]
        level.player.rect.center = checkpoint.rect.center
        level.player.hp = 1
        level._collect(0)
        assert checkpoint.active and level.player.hp == s.VIDA_MAXIMA
        assert save.load()['character'] == character
        assert save.load()['level'] == level_id
        expected = checkpoint.respawn_point
        level.retry()
        assert tuple(level.player.spawn) == expected
        assert game.save['character'] == character
        assert not any(game.debug.values())
        assert level.draw_presentation(game.presentation)
        art = level.pradera_art if level_id == 'level1' else level.castle_art
        expected_image = game.assets.image(f'art/personajes/{character}_reposo_fuente_v1.png')
        frames, _ = art.animations['idle']
        assert frames[0][0].get_parent() is expected_image
    pygame.quit()
