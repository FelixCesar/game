import pygame
from general.entities.entity import Entity


def test_buffer_freezes_and_becomes_safe_when_its_source_is_paused():
    from niveles._14_youtube.enemigos.buffer import Buffer
    from niveles._14_youtube.mapas.video_map import video_map
    world=video_map('archivo');world.video_paused=False;world.video_dt=.1
    enemy=Buffer(480,170,{'patrol_min':440,'patrol_max':500})
    player=Entity(460,178,10,14)
    for _ in range(4):enemy.update(.1,player,world)
    assert enemy.state=='warn'
    before=(enemy.clock,enemy.rect.copy(),enemy.walk_time)
    world.video_paused=True;world.video_dt=0
    for _ in range(12):enemy.update(.1,player,world)
    assert before==(enemy.clock,enemy.rect,enemy.walk_time) and enemy.damage==0
    enemy.take_hit(1);enemy.flash.stop();enemy.take_hit(1)
    assert not enemy.alive and enemy.damage==0


def test_intrusive_window_warns_locks_target_and_respects_safe_pads():
    from niveles._14_youtube.enemigos.intrusive_window import IntrusiveWindow
    from niveles._14_youtube.mapas.video_map import video_map
    world=video_map('anuncio');world.video_paused=True;world.video_dt=0
    player=Entity(400,498,10,14)
    enemy=IntrusiveWindow(416,512)
    enemy.sheltered=True
    enemy.update(5,player,world)
    assert enemy.state=='hidden' and enemy.damage==0
    enemy.sheltered=False
    enemy.update(enemy.REST,player,world)
    assert enemy.state=='warn' and enemy.damage==0
    target=enemy.rect.copy();player.rect.x+=100
    enemy.update(enemy.WARNING-.05,player,world)
    assert enemy.rect==target and enemy.damage==0
    enemy.update(.06,player,world)
    assert enemy.state=='attack' and enemy.damage==1
    enemy.take_hit(1);enemy.flash.stop();enemy.take_hit(1)
    assert not enemy.alive and enemy.damage==0


def test_scene_updates_interface_while_buffer_and_video_are_frozen():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.enemigos.buffer import Buffer
    from niveles._14_youtube.enemigos.intrusive_window import IntrusiveWindow
    game=Game()
    try:
        level=open_level(game,'youtube');game.scenes.replace(level)
        if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
        level.player.rect.midbottom=(464,192);level.player.pos.update(level.player.rect.topleft)
        level.player.on_ground=True;level.playback.toggle()
        intruder=IntrusiveWindow(464,192);intruder.clock=intruder.REST-.05
        level.enemies.append(intruder)
        buffer=next(e for e in level.enemies if isinstance(e,Buffer))
        before=(buffer.clock,buffer.rect.copy())
        for _ in range(12):game.input.update([]);level.update(1/60)
        assert before==(buffer.clock,buffer.rect) and buffer.damage==0
        assert intruder.state=='warn' and intruder.clock>0
        assert level.playback.time==0 and level.time>0
        from general.scenes.pause_scene import PauseScene
        clock=intruder.clock
        game.scenes.push(PauseScene(game,level));level.update(1)
        assert intruder.clock==clock and before==(buffer.clock,buffer.rect)
    finally:pygame.quit()


def test_three_native_sources_and_sixteen_poses_do_not_change_physics_when_drawn():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._14_youtube.mapas.video_map import FLAGS,ANCHORS
    game=Game()
    try:
        game.save['flags']=list(FLAGS.values())
        for character,reduced in (('hombre',False),('mujer',True)):
            game.save['character']=character;game.save['options']['reduce_effects']=reduced
            level=open_level(game,'youtube');game.scenes.replace(level)
            if getattr(game.scenes.top,'mode',None)=='entry':game.scenes.top._finish()
            screens=[]
            for tab in ('archivo','anuncio','directo'):
                level.player.on_ground=True
                assert level._switch_tab(tab)
                moving=[p.rect.copy() for p in level.tilemap.moving]
                enemies=[e.rect.copy() for e in level.enemies]
                assert level.draw_presentation(game.presentation)
                assert moving==[p.rect for p in level.tilemap.moving]
                assert enemies==[e.rect for e in level.enemies]
                screens.append(pygame.image.tobytes(game.presentation,'RGB'))
            assert len(set(screens))==3
            art=level.video_art
            assert [len(p) for p in art.enemy_art.frames]==[8,8]
            source=pygame.image.tobytes(art.backgrounds['archivo'],'RGB')
            level.draw_presentation(game.presentation)
            assert source==pygame.image.tobytes(art.backgrounds['archivo'],'RGB')
    finally:pygame.quit()
