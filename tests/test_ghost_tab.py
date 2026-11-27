import pygame
import pytest

from general.core.game import Game
from general.scenes.campaign_scene import CampaignScene
open_level=CampaignScene  # Contrato histórico de la Pestaña Fantasma; rediseño en D09.


def prepare(game):
    game.save['flags'] = ['youtube_intro', 'youtube_boss_intro', *(f'youtube_node_{i}' for i in range(4))]
    scene = open_level(game, 'youtube')
    game.scenes.replace(scene)
    return scene


def test_exit_requires_ghost_defeat_and_old_progress_is_preserved():
    game = Game()
    try:
        scene = prepare(game)
        assert scene.bosses and not scene.word_done
        game.save['flags'].append('youtube_done')
        scene.retry()
        assert not scene.bosses and scene.word_done
    finally:
        pygame.quit()


def test_wrong_tab_cannot_mute_and_each_window_allows_one_hit():
    from niveles._14_youtube.jefes.ghost_tab import GhostTab
    boss = GhostTab(2670, 252)
    player = type('Player', (), {'rect': pygame.Rect(2600,274,10,14)})()
    boss.activate()
    assert not boss.mute(boss.audible_tab)
    boss.update(boss.WARN_TIME, player, None)
    boss.update(boss.ATTACK_TIME, player, None)
    assert not boss.mute((boss.audible_tab+1)%3)
    assert boss.mute(boss.audible_tab)
    boss.take_hit(1)
    boss.flash.stop()
    boss.take_hit(1)
    assert boss.hp == boss.max_hp-1
    previous = boss.audible_tab
    boss.update(boss.MUTED_TIME, player, None)
    assert boss.audible_tab != previous and not boss.can_be_hit(player)


def test_scene_requires_console_proximity_and_correct_tab_to_mute():
    game = Game()
    try:
        scene = prepare(game)
        boss = scene.bosses[0]
        boss.activate()
        boss.state = 'listen'
        scene.active_tab = boss.audible_tab
        game.input._pressed = {'interact'}
        scene._puzzles()
        assert boss.state == 'listen'
        scene.player.rect.topleft = scene.TAB_CONSOLE.topleft
        scene.active_tab = (boss.audible_tab+1)%3
        scene._puzzles()
        assert boss.state == 'listen'
        scene.active_tab = boss.audible_tab
        scene._puzzles()
        assert boss.state == 'muted'
        boss.hp = 1
        scene.retry()
        assert scene.stage == 4 and scene.bosses[0].hp == 3 and not scene.word_done
    finally:
        pygame.quit()


def test_muting_plays_one_confirmation(monkeypatch):
    game = Game()
    try:
        scene = prepare(game)
        boss = scene.bosses[0]
        boss.activate()
        boss.state = 'listen'
        scene.player.rect.topleft = scene.TAB_CONSOLE.topleft
        scene.player.pos.update(scene.player.rect.topleft)
        scene.active_tab = boss.audible_tab
        sounds = []
        monkeypatch.setattr(game.audio, 'play_sfx', sounds.append)
        game.input._pressed = {'interact'}
        scene.update(1/60)
        assert sounds.count('ui_confirm.wav') == 1
    finally:
        pygame.quit()


@pytest.mark.parametrize('reduced', [False, True])
def test_arena_render_and_saved_defeat(reduced):
    game = Game()
    try:
        game.save['options']['reduce_effects'] = reduced
        scene = prepare(game)
        scene.player.rect.topleft = (2520,274)
        scene.player.pos.update(scene.player.rect.topleft)
        scene.update(1/60)
        boss = scene.bosses[0]
        assert boss.active
        scene.camera.update(boss.rect,0,snap=True)
        for state in ('warn', 'attack', 'listen', 'muted'):
            boss.state = state
            assert scene.draw_presentation(game.presentation)
        boss.alive = False
        scene._on_enemy_killed(boss)
        assert scene.word_done and 'youtube_boss_done' in game.save['flags']
        scene.retry()
        assert not scene.bosses and scene.word_done
    finally:
        pygame.quit()
