import pygame
import pytest

import settings as s
from general.core.game import Game
from general.scenes.levels import open_level


NEW_LEVELS = ('missing', 'sandbox', 'explorer', 'whatsapp', 'youtube', 'root')


def enter(game, level_id):
    game.save['flags'].append(f'{level_id}_intro')
    game.save['flags'].append(f'{level_id}_entry_cinematic')
    scene = open_level(game, level_id)
    game.scenes.replace(scene)
    if getattr(game.scenes.top,'flag',None)=='threshold_v1_betrayal':game.scenes.top._finish()
    return scene


def place(scene, rect):
    scene.player.rect.topleft = rect.topleft
    scene.player.pos.update(scene.player.rect.topleft)
    scene.player.vel.update(0, 0)


@pytest.mark.parametrize('level_id', NEW_LEVELS)
@pytest.mark.parametrize('character,reduced', [('hombre', False), ('mujer', True)])
def test_campaign_level_loads_draws_retries_and_has_gated_exit(level_id, character, reduced):
    assert level_id in s.NIVELES
    game = Game()
    try:
        game.save['character'] = character
        game.save['options']['reduce_effects'] = reduced
        scene = enter(game, level_id)
        if level_id=='whatsapp':
            assert (scene.tilemap.width,scene.tilemap.height)==(640,1152)
        elif level_id=='youtube':
            assert (scene.tilemap.width,scene.tilemap.height)==(960,384)
        elif level_id=='root':assert (scene.tilemap.width,scene.tilemap.height)==(480,272)
        else:assert scene.tilemap.width >= 1920
        if level_id!='root':assert len(scene.checkpoints) >= 2
        else:assert scene.cursor.active and scene.tilemap.solids_in(pygame.Rect(0,0,16,208))
        assert not scene.word_done
        for _ in range(10):
            game.input.update([])
            scene.update(1 / 60)
        scene.draw(game.surface)
        assert scene.draw_presentation(game.presentation)
        scene.retry()
        assert scene.player.hp == s.VIDA_MAXIMA
        assert not scene.word_done
    finally:
        pygame.quit()


def test_echo_expires_safely_and_only_crossing_seal_commits_progress():
    game = Game()
    try:
        scene = enter(game, 'missing')
        place(scene, scene.nodes[0].rect)
        game.input._pressed = {'interact'}
        scene._puzzles()
        assert scene.echo and scene.stage == 0
        assert not scene.tilemap.layers['solid'][10][40]
        game.input._pressed.clear()
        scene.time = scene.ECO_TIEMPO + .1
        scene._puzzles()
        assert scene.echo is None and scene.tilemap.layers['solid'][10][40]
        game.input._pressed = {'interact'}
        scene._puzzles()
        game.input._pressed.clear()
        place(scene, pygame.Rect(660, 274, 10, 14))
        scene._puzzles()
        assert scene.stage == 1 and 'missing_node_0' in game.save['flags']
        scene.retry()
        assert scene.stage == 1 and not scene.tilemap.layers['solid'][10][40]
    finally:
        pygame.quit()


def test_backstage_bounce_replaces_the_old_pulse_console():
    game = Game()
    try:
        scene = enter(game, 'sandbox')
        pad = scene.bounce_pads[0]
        place(scene,pygame.Rect(pad.x,pad.top-scene.player.rect.h,10,14))
        scene.player.on_ground = True
        scene.update(1/60)
        assert not scene.nodes and scene.player.vel.y==scene.BOUNCE_SPEED
        assert not scene.word_done
    finally:
        pygame.quit()


def test_chat_quote_opens_reply_bridge_without_holding_a_read_console():
    game = Game()
    try:
        scene = enter(game, 'whatsapp')
        from niveles._13_whatsapp.mapas.chat_map import MESSAGES
        message=MESSAGES[0]
        scene.player.rect.midbottom=message.feet
        scene.player.pos.update(scene.player.rect.topleft)
        scene.player.on_ground=True
        game.input._pressed={'interact'}
        scene._puzzles()
        assert scene.conversation.verified=={'lamp'}
        flags=game.save['flags'][:]
        game.input._pressed.clear()
        scene._puzzles()
        assert game.save['flags']==flags and not scene.word_done
    finally:
        pygame.quit()


def test_youtube_cannot_skip_to_ad_or_verify_frame_without_video_pause():
    game = Game()
    try:
        scene = enter(game, 'youtube')
        from niveles._14_youtube.mapas.video_map import GOALS,FLAGS
        assert not scene._switch_tab('anuncio')
        scene.player.rect.midbottom=GOALS['archivo'].midbottom
        scene.player.pos.update(scene.player.rect.topleft);scene.player.on_ground=True
        game.input._pressed = {'interact'}
        scene._puzzles()
        assert FLAGS['archivo'] not in game.save['flags']
        scene.playback.toggle()
        scene._puzzles()
        assert FLAGS['archivo'] in game.save['flags'] and not scene.word_done
    finally:
        pygame.quit()


def test_explorer_downloads_branch_does_not_complete_origin():
    game=Game()
    try:
        scene=enter(game,'explorer')
        portal=next(p for p in scene.portals if p.properties['room']=='inicio' and p.properties['target']=='descargas')
        place(scene,portal.rect)
        game.input._pressed={'interact'}
        scene._puzzles()
        assert scene.room=='descargas' and not scene.word_done
        assert 'explorer_v2_origin' not in game.save['flags']
    finally:pygame.quit()


def test_cursor_locks_aim_has_recovery_and_three_phases():
    from niveles._15_umbral.jefes.cursor_boss import CursorBoss
    from general.entities.entity import Entity
    boss = CursorBoss(2600, 256)
    player = Entity(2640, 274, 10, 14)
    boss.activate()
    boss.update(.6, player, None)
    target = boss.target.copy()
    player.rect.x += 100
    boss.update(.39, player, None)
    assert boss.target == target and not boss.can_be_hit(player)
    boss.update(.02, player, None)
    assert boss.attack_rect() == target
    boss.update(boss.ATTACK_TIME, player, None)
    assert boss.can_be_hit(player)
    boss.take_hit(1)
    boss.take_hit(1)
    assert boss.hp == 11
    boss.hp = 8
    assert boss.phase == 2
    boss.hp = 4
    assert boss.phase == 3


def test_final_arena_closes_behind_pix_and_reopens_after_defeat():
    game = Game()
    try:
        scene = enter(game, 'root')
        scene.update(1/60)
        assert scene.cursor.active and not scene.word_done
        assert scene.tilemap.solids_in(pygame.Rect(464,160,16,48))
        boss = scene.cursor
        boss.alive = False
        scene._on_enemy_killed(boss)
        assert scene.word_done and not boss.active and 'root_done' in game.save['flags']
    finally:
        pygame.quit()


@pytest.mark.parametrize('level_id', tuple(name for name in NEW_LEVELS if name not in ('explorer','whatsapp','youtube')))
def test_campaign_completion_unlocks_exit_and_persists_without_duplicate_flags(level_id):
    game = Game()
    try:
        scene = enter(game, level_id)
        for _ in getattr(scene,'nodes',()):
            scene._complete_node()
        if level_id=='sandbox':
            place(scene,pygame.Rect(scene.tilemap.width-200,274,10,14))
            scene.update(1/60)
            game.save['flags'].append('sandbox_exit_cinematic')
        if level_id in ('root', 'whatsapp', 'youtube'):
            assert not scene.word_done
            boss = scene.cursor if level_id=='root' else scene.bosses[0]
            boss.alive = False
            scene._on_enemy_killed(boss)
            if level_id == 'root':assert game.save['endings'] == []  # El retorno real se confirma en D11.
        assert scene.word_done
        scene._go(s.NIVELES[level_id]['next'])
        from general.core import save
        stored = save.load()
        assert f'{level_id}_done' in stored['flags']
        assert len(stored['flags']) == len(set(stored['flags']))
    finally:
        pygame.quit()


@pytest.mark.parametrize('level_id', ('root',))
def test_every_console_is_reachable_with_real_player_physics(level_id):
    """Geometría: sin teletransporte ni mejoras de salto; combate probado por separado."""
    from general.entities.player import Player
    from general.core.input import Input
    from general.world.campaign_maps import campaign_map, LAYOUTS
    pygame.init()
    tilemap = campaign_map(level_id)
    player = Player((48, 274))
    controls = Input()
    def frame(keys):
        events = [pygame.event.Event(pygame.KEYUP, key=k) for k in controls._keys-set(keys)]
        events += [pygame.event.Event(pygame.KEYDOWN, key=k) for k in set(keys)-controls._keys]
        controls.update(events)
        player.update(1/60, controls, tilemap)
    def walk(x):
        for _ in range(2400):
            delta = x-player.rect.centerx
            if abs(delta) <= 3:
                for _ in range(8):frame([])
                return
            frame([pygame.K_d if delta > 0 else pygame.K_a])
        pytest.fail(f'{level_id}: no llega a X={x}, posición {player.rect}')
    def jump(x, bottom):
        for tick in range(120):
            keys = [pygame.K_SPACE] if tick < 35 else []
            delta = x-player.rect.centerx
            if abs(delta) > 3:keys.append(pygame.K_d if delta > 0 else pygame.K_a)
            frame(keys)
            if tick > 10 and player.on_ground:
                assert player.rect.bottom == bottom, (level_id, x, bottom, player.rect)
                return
        pytest.fail(f'{level_id}: salto sin aterrizaje a {x}, {bottom}')
    try:
        for _ in range(8):frame([])
        count = 3 if level_id == 'root' else 4
        for stage in range(count):
            low, high = LAYOUTS[level_id][stage*2:stage*2+2]
            walk(low[0]*16-20)
            jump(low[0]*16+16, low[1]*16)
            walk((low[0]+low[2])*16-6)
            jump(high[0]*16+12, high[1]*16)
            walk((30, 67, 107, 148)[stage]*16+12)
            for row in range(18):
                tilemap.layers['solid'][row][(stage+1)*40] = None
                tilemap.layers['glitch_walls'][row][(stage+1)*40-2] = None
    finally:
        pygame.quit()
