import pygame
from general.entities.entity import Entity


def test_forwarder_warns_limits_copies_and_stops_when_source_is_quoted():
    from niveles._13_whatsapp.enemigos.forwarder import Forwarder
    enemy=Forwarder(400,906,{'source':'name','patrol_min':384,'patrol_max':448})
    player=Entity(416,914,10,14)
    states=set();children=[]
    for _ in range(1200):
        enemy.update(1/60,player,None);states.add(enemy.state)
        children.extend(enemy.spawned);enemy.spawned.clear()
        if enemy.state!='dash':assert enemy.damage==0
    assert {'idle','warn','split','dash','recover'}<=states
    assert len(children)==enemy.MAX_COPIES and all(c.is_copy for c in children)
    for child in children:
        for _ in range(500):child.update(1/60,player,None)
        assert not child.spawned
    enemy.quiet()
    assert not enemy.alive and enemy.damage==0 and not enemy.spawned


def test_hitting_a_voice_cancels_its_wave_and_death_cannot_leave_damage():
    from niveles._13_whatsapp.enemigos.voice_note import VoiceNote
    from niveles._13_whatsapp.arte.voice_wave import VoiceWave
    wave=VoiceWave((500,704),-1);wave.update(1.3)
    enemy=VoiceNote(wave)
    assert wave.hitbox
    enemy.take_hit(1)
    assert wave.hitbox is None and wave.state=='rest'
    enemy.flash.stop();enemy.take_hit(1)
    assert not enemy.alive and wave.hitbox is None


def test_sources_quiet_only_linked_copies_and_dead_voice_removes_its_hitbox():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._13_whatsapp.mapas.chat_map import MESSAGES
    from niveles._13_whatsapp.enemigos.forwarder import Forwarder
    from niveles._13_whatsapp.enemigos.voice_note import VoiceNote
    game=Game()
    try:
        level=open_level(game,'whatsapp');game.scenes.replace(level)
        source=next(m for m in MESSAGES if m.ident=='name')
        level.player.rect.midbottom=source.feet;level.player.pos.update(level.player.rect.topleft)
        level.player.on_ground=True;game.input._pressed={'interact'}
        level._puzzles()
        assert all(not e.alive for e in level.enemies if isinstance(e,Forwarder) and e.source=='name')
        assert any(e.alive for e in level.enemies if isinstance(e,Forwarder) and e.source=='voice')
        note=next(e for e in level.enemies if isinstance(e,VoiceNote));wave=note.wave
        note.take_hit(1);note.flash.stop();note.take_hit(1);level._combat(0)
        assert note not in level.enemies and wave not in level.waves
        assert level.chat_defeats
        level.retry()
        assert len(level.waves)==3
        assert not any(e.source=='name' for e in level.enemies if isinstance(e,Forwarder))
    finally:pygame.quit()


def test_native_art_is_distinct_and_drawing_does_not_mutate_geometry_or_sources():
    from general.core.game import Game
    from general.scenes.levels import open_level
    game=Game()
    try:
        for character,reduced in (('hombre',False),('mujer',True)):
            game.save['character']=character;game.save['options']['reduce_effects']=reduced
            level=open_level(game,'whatsapp')
            assert level.draw_presentation(game.presentation)
            art=level.chat_art
            assert [len(frames) for frames in art.enemies.frames]==[8,8]
            assert art.background.get_height()>art.background.get_width()
            source=pygame.image.tobytes(art.background,'RGB')
            boxes=[e.rect.copy() for e in level.enemies]
            images=[]
            for x,y in ((112,1120),(128,832),(480,544)):
                level.player.rect.midbottom=(x,y);level.player.pos.update(level.player.rect.topleft)
                level.camera.update(level.player.rect,0,snap=True)
                level.draw_presentation(game.presentation)
                images.append(pygame.image.tobytes(game.presentation,'RGB'))
            assert len(set(images))==3 and boxes==[e.rect for e in level.enemies]
            assert source==pygame.image.tobytes(art.background,'RGB')
    finally:pygame.quit()
