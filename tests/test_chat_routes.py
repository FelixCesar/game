import pygame


def test_sources_open_their_reply_bridges_in_any_order_and_copies_never_verify():
    from niveles._13_whatsapp.mapas.chat_map import Conversation
    chat=Conversation()
    assert chat.quote('copy_voice')=='forwarded' and chat.noise==1
    for _ in range(20):chat.quote('copy_voice')
    assert chat.noise<=chat.MAX_NOISE and not chat.verified
    assert chat.quote('voice')=='verified'
    assert chat.quote('voice')=='already'
    assert chat.verified=={'voice'} and chat.noise==0
    assert chat.quote('invalid')=='invalid'
    chat.quote('lamp');chat.quote('name')
    assert chat.complete
    chat.quote('copy_voice')
    assert chat.noise
    assert chat.quote('voice')=='already' and chat.noise==0


def test_only_versioned_known_sources_restore_progress():
    from niveles._13_whatsapp.mapas.chat_map import Conversation
    chat=Conversation(['whatsapp_node_0','whatsapp_done','chat_v2_quote:voice',
                       'chat_v2_quote:unknown','chat_v2_quote:voice'])
    assert chat.verified=={'voice'} and not chat.complete


def test_voice_wave_has_visual_warning_then_a_moving_jumpable_hitbox():
    from niveles._13_whatsapp.arte.voice_wave import VoiceWave
    wave=VoiceWave((300,704),-1)
    wave.update(.8)
    assert wave.state=='warn' and wave.hitbox is None
    wave.update(.3)
    assert wave.state=='wave' and wave.hitbox
    before=wave.hitbox.x
    wave.update(.2)
    assert wave.hitbox.x<before
    feet=pygame.Rect(wave.hitbox.centerx,670,10,14)
    assert not feet.colliderect(wave.hitbox)


def test_keyboard_can_recover_from_copy_and_finish_the_vertical_conversation():
    from niveles._13_whatsapp.herramientas.verify_chat_route import run
    from general.core.game import Game
    game=Game()
    try:
        assert run(game)[2]>0
        assert not game.input._keys
        assert 'chat_v2_voice' in game.save['flags']
        assert 'whatsapp_done' in game.save['flags']
    finally:pygame.quit()


def test_pause_retry_and_old_flags_do_not_complete_the_new_voice():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from general.scenes.pause_scene import PauseScene
    from niveles._13_whatsapp.mapas.chat_map import MESSAGES,BRIDGES
    game=Game()
    try:
        game.save['flags']=['whatsapp_done','whatsapp_boss_done','whatsapp_node_0']
        level=open_level(game,'whatsapp');game.scenes.replace(level)
        assert not level.conversation.complete and not level.word_done
        assert not any(o.type=='campaign_node' for o in level.tilemap.objects)
        assert level.tilemap.height>level.tilemap.width
        for m in MESSAGES[:2]:
            level.player.rect.midbottom=m.feet
            level.player.pos.update(level.player.rect.topleft)
            level.player.on_ground=True;game.input._pressed={'interact'}
            level._puzzles()
        before=(level.time,level.player.rect.copy(),[(w.state,w.clock) for w in level.waves])
        game.scenes.push(PauseScene(game,level));level.update(2)
        assert before==(level.time,level.player.rect,[(w.state,w.clock) for w in level.waves])
        game.scenes.pop();level.retry()
        assert level.conversation.verified=={'lamp'} and not level.word_done
        x,y,w=BRIDGES['lamp'][0]
        assert level.tilemap.tiles_in('platforms',pygame.Rect(x,y,w,16))
        for reduced in (False,True):
            game.save['options']['reduce_effects']=reduced
            game.audio.enabled=not reduced
            assert level.draw_presentation(game.presentation)
        assert 'whatsapp_done' in game.save['flags']
    finally:pygame.quit()
