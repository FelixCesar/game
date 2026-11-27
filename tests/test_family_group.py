import pygame
import pytest

from general.core.game import Game
from general.scenes.campaign_scene import CampaignScene

# Contrato del jefe anterior; el rediseño de Grupo Familiar corresponde a D06.
open_level=CampaignScene


def prepare(game):
    game.save['flags'] = ['whatsapp_intro', 'whatsapp_boss_intro', *(f'whatsapp_node_{i}' for i in range(4))]
    scene = open_level(game, 'whatsapp')
    game.scenes.replace(scene)
    return scene


def test_verified_messages_do_not_bypass_family_group_and_retry_restores_fight():
    game = Game()
    try:
        scene = prepare(game)
        assert not scene.word_done and len(scene.bosses) == 1
        boss = scene.bosses[0]
        assert not boss.active
        scene.player.rect.topleft = (2520, 274)
        scene.player.pos.update(scene.player.rect.topleft)
        scene.update(1/60)
        assert boss.active
        scene.retry()
        assert scene.stage == 4 and scene.bosses[0].hp == scene.bosses[0].max_hp
        assert not scene.word_done
    finally:
        pygame.quit()


def test_verification_opens_only_two_hits_and_requires_a_new_original():
    from niveles._13_whatsapp.jefes.family_group import FamilyGroup
    boss = FamilyGroup(2670, 252)
    boss.activate()
    boss.take_hit(1)
    assert boss.hp == boss.max_hp
    assert not boss.verify()
    player = type('Player', (), {'rect': pygame.Rect(2600,274,10,14)})()
    boss.update(boss.WARN_TIME, player, None)
    boss.update(boss.ATTACK_TIME, player, None)
    assert boss.verify()
    for _ in range(3):
        boss.flash.stop()
        boss.take_hit(1)
    assert boss.hp == boss.max_hp-2
    assert not boss.verify()
    boss.update(boss.VERIFIED_TIME, player, None)
    assert not boss.verify()
    boss.update(boss.WARN_TIME, player, None)
    boss.update(boss.ATTACK_TIME, player, None)
    assert boss.verify()


@pytest.mark.parametrize('flag', ['whatsapp_boss_done', 'whatsapp_done'])
def test_existing_completed_progress_does_not_force_a_new_fight(flag):
    game = Game()
    try:
        scene = prepare(game)
        game.save['flags'].append(flag)
        scene.retry()
        assert scene.word_done and not scene.bosses
    finally:
        pygame.quit()


@pytest.mark.parametrize('reduced', [False, True])
def test_defeat_persists_opens_exit_and_draws_boss_states(reduced):
    game = Game()
    try:
        game.save['options']['reduce_effects'] = reduced
        scene = prepare(game)
        boss = scene.bosses[0]
        boss.activate()
        scene.camera.update(boss.rect, 0, snap=True)
        for state in ('warn', 'attack', 'rest'):
            boss.state = state
            assert scene.draw_presentation(game.presentation)
        boss.alive = False
        scene._on_enemy_killed(boss)
        assert scene.word_done and 'whatsapp_boss_done' in game.save['flags']
        scene.retry()
        assert scene.word_done and not scene.bosses
    finally:
        pygame.quit()
