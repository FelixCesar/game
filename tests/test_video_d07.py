import pygame
import pytest


def test_pause_budget_freezes_only_video_and_recovers_only_at_safe_pads():
    from niveles._14_youtube.arte.video_playback import VideoPlayback
    video=VideoPlayback()
    assert video.toggle()
    video.update(2,safe=False)
    assert video.time==0 and video.reserve==1 and video.paused
    video.update(1.5,safe=False)
    assert not video.paused and video.reserve==0 and video.time==pytest.approx(.5)
    video.update(2,safe=False)
    assert video.reserve==0 and not video.toggle()
    video.update(2,safe=True)
    assert video.reserve>0 and video.toggle()


def test_three_tabs_have_different_geometry_and_dynamic_collision_matches_image():
    from niveles._14_youtube.mapas.video_map import video_map
    worlds=[video_map(tab) for tab in ('archivo','anuncio','directo')]
    assert len({(w.width,w.height) for w in worlds})==3
    assert len({tuple(tuple(bool(v) for v in row) for row in w.layers['platforms']) for w in worlds})==3
    world=worlds[0];platform=world.moving[0]
    before=platform.rect.copy();platform.update(1)
    assert platform.rect!=before
    assert platform.rect in world.tiles_in('platforms',platform.rect)


def test_pausing_video_keeps_player_and_interface_alive_but_escape_freezes_everything():
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        level=open_level(game,'youtube');game.scenes.replace(level)
        if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
        for _ in range(5):game.input.update([]);level.update(1/60)
        level.player.hp=3
        level.playback.toggle();clock=level.playback.time
        rect=level.tilemap.moving[0].rect.copy();x=level.player.rect.x
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_d)])
        for _ in range(10):level.update(1/60)
        assert level.playback.time==clock and level.tilemap.moving[0].rect==rect
        assert level.player.rect.x>x and level.time>0 and level.player.hp==3
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
        level.update(1/60)
        before=(level.time,level.playback.reserve,level.player.rect.copy())
        game.input.update([]);level.update(2)
        assert before==(level.time,level.playback.reserve,level.player.rect)
    finally:pygame.quit()


def test_platform_carries_player_and_tab_change_keeps_health_budget_and_safe_anchors():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS,ANCHORS
    game=Game()
    try:
        level=open_level(game,'youtube');game.scenes.replace(level)
        if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
        platform=level.tilemap.moving[0]
        level.player.rect.midbottom=(platform.rect.centerx,platform.rect.top)
        level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
        level.update(1/60)
        assert level.player.rect.bottom==platform.rect.top and level.player.on_ground
        assert not level._switch_tab('anuncio')
        game.save['flags'].append(FLAGS['archivo'])
        assert not level._switch_tab('anuncio')  # No cambiar en mitad de un ascensor.
        level.player.rect.midbottom=ANCHORS['archivo']['start']
        level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
        level.player.hp=2;level.playback.reserve=1.25
        assert level._switch_tab('anuncio')
        assert level.player.hp==2 and level.playback.reserve==1.25 and level.tab=='anuncio'
        assert level.player.rect.midbottom==ANCHORS['anuncio']['start']
        assert not level.tilemap.solids_in(level.player.rect)
        game.input.update([]);level.update(1/60)
        assert level.player.hp==2
        level.retry()
        assert level.tab=='anuncio' and not level.word_done
    finally:pygame.quit()


def test_keyboard_crosses_three_distinct_tabs_with_limited_pause():
    from niveles._14_youtube.herramientas.verify_video_route import run
    from general.core.game import Game
    game=Game()
    try:
        assert run(game)[2]>0
        assert not game.input._keys
        assert 'video_v2_route_done' in game.save['flags']
        assert 'youtube_done' not in game.save['flags']
    finally:pygame.quit()


def test_static_landing_takes_priority_when_elevator_overlaps_the_ledge():
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        level=open_level(game,'youtube');game.scenes.replace(level)
        if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
        level.playback.time=2
        platform=level.tilemap.moving[0];platform.update(2)
        level.player.rect.midbottom=(288,224)
        level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
        level.update(1/60)
        assert level.player.rect.bottom==224 and level.player.on_ground
        assert platform.rect.top>224
    finally:pygame.quit()


@pytest.mark.parametrize('character,reduced',[('hombre',False),('mujer',True)])
def test_old_progress_cannot_skip_new_tabs_and_draws_preserve_collision(character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS,ANCHORS
    game=Game()
    try:
        game.save['character']=character;game.save['options']['reduce_effects']=reduced
        game.save['flags']=['youtube_done','youtube_node_0','video_v2_tab:directo']
        level=open_level(game,'youtube');game.scenes.replace(level)
        if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
        assert level.tab=='archivo' and not level.word_done
        game.save['flags'].append(FLAGS['archivo'])
        level.player.rect.midbottom=ANCHORS['archivo']['end']
        level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
        level._set_anchor('end')
        assert level._switch_tab('anuncio')
        game.input.update([]);level.update(1/60)
        assert level._switch_tab('archivo')
        assert level.player.rect.midbottom==ANCHORS['archivo']['end']
        assert not level.tilemap.solids_in(level.player.rect)
        boxes=[p.rect.copy() for p in level.tilemap.moving];clock=level.playback.time
        for _ in range(3):assert level.draw_presentation(game.presentation)
        assert boxes==[p.rect for p in level.tilemap.moving] and clock==level.playback.time
        assert 'youtube_done' in game.save['flags']
    finally:pygame.quit()


def test_reopening_completed_live_tab_does_not_spawn_inside_exit():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS
    game=Game()
    try:
        game.save['flags']=[*FLAGS.values(),'video_v2_tab:directo','video_v2_anchor:directo:end']
        level=open_level(game,'youtube');game.scenes.replace(level)
        if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
        assert level.word_done
        game.input.update([]);level.update(1/60)
        assert game.scenes.top is level
        assert not level.exits[0].rect.colliderect(level.player.rect)
        assert not level.tilemap.solids_in(level.player.rect)
    finally:pygame.quit()
