import pygame
import pytest
from general.entities.entity import Entity


def test_group_needs_the_requested_original_and_one_hit_per_opening():
    from niveles._13_whatsapp.jefes.conversation_group import ConversationGroup
    boss=ConversationGroup();player=Entity(180,274,10,14)
    boss.activate()
    assert not boss.quote('lamp') and not boss.can_be_hit(player)
    boss.update(boss.WARNING,player,None)
    boss.update(boss.ATTACK,player,None)
    assert boss.state=='rest'
    assert not boss.quote('copy_lamp')
    assert boss.state=='warn'
    boss.update(boss.WARNING,player,None);boss.update(boss.ATTACK,player,None)
    assert boss.quote('lamp') and boss.can_be_hit(player)
    boss.take_hit(1);boss.take_hit(1)
    assert boss.hp==2 and not boss.can_be_hit(player)
    assert boss.expected=='name' and boss.phase==2


def test_attack_aim_locks_after_warning_and_idle_boss_cannot_hurt():
    from niveles._13_whatsapp.jefes.conversation_group import ConversationGroup
    boss=ConversationGroup();player=Entity(180,274,10,14)
    boss.update(10,player,None)
    assert boss.clock==0 and boss.attack_rect() is None
    boss.hp=2;boss.turn=1;boss.activate()
    boss.update(.8,player,None);target=boss.target.copy()
    player.rect.x=500;boss.update(.3,player,None)
    assert boss.target==target
    boss.update(.1,player,None)
    assert boss.attack_rect() is not None


@pytest.mark.parametrize('mode',['entry','discovery','boss','defeat','exit'])
@pytest.mark.parametrize('character,reduced',[('hombre',False),('mujer',True)])
def test_movies_freeze_world_skip_once_and_release_channels(mode,character,reduced):
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._13_whatsapp.cinematicas.chat_cinematic_scene import ChatCinematicScene
    game=Game()
    try:
        game.save['character']=character;game.save['options']['reduce_effects']=reduced
        game.save['flags']=['chat_v2_quote:'+s for s in ('lamp','name','voice')]
        game.audio.enabled=False
        level=open_level(game,'whatsapp');game.scenes.replace(level)
        game.scenes.top._finish()
        movie=ChatCinematicScene(game,level,mode);game.scenes.push(movie)
        before=(level.time,level.player.rect.copy(),level.player.hp)
        played=[];movie._play=played.append
        class Channel:
            stopped=False;volume=0
            def stop(self):self.stopped=True
            def set_volume(self,value):self.volume=value
        channel=Channel();movie.channels.append(channel)
        for step in (.5,.8,.7):
            game.input._pressed=set();game.scenes.update(step)
            assert movie.draw_presentation(game.presentation)
        assert before==(level.time,level.player.rect,level.player.hp)
        assert played==[name for at,name in movie.cues if at<=2]
        game.input._pressed={'pause'};movie.update(.01)
        assert movie.finished and not movie.channels and channel.stopped and channel.volume==1
        top=game.scenes.top;movie._finish()
        assert game.scenes.top is top and game.save['flags'].count(movie.flag)==1
    finally:pygame.quit()


def test_old_voice_cannot_skip_boss_retry_keeps_sources_and_victory_recovers_movie():
    from general.core.game import Game
    from general.scenes.levels import open_level
    from niveles._13_whatsapp.cinematicas.chat_cinematic_scene import ChatCinematicScene
    game=Game()
    try:
        game.save['flags']=['chat_v2_quote:'+s for s in ('lamp','name','voice')]
        game.save['flags']+=['chat_v2_voice','whatsapp_done','chat_v3_movie_entry']
        level=open_level(game,'whatsapp');game.scenes.replace(level)
        assert not level.word_done
        game.save['flags']+=['chat_v3_discovery','chat_v3_movie_boss']
        level.retry()
        assert level.group.hp==3 and level.in_sanctuary and level.conversation.complete
        assert level.player.rect.bottom==288
        level.group.alive=False;level._on_enemy_killed(level.group)
        assert level.BOSS_FLAG in game.save['flags']
        # Cerrar durante la derrota no obliga a pelear de nuevo.
        game.scenes.pop()
        restored=open_level(game,'whatsapp');game.scenes.replace(restored)
        assert isinstance(game.scenes.top,ChatCinematicScene) and game.scenes.top.mode=='defeat'
        game.scenes.top._finish()
        assert restored.word_done and restored.group is None
        restored._go('desktop')
        assert game.scenes.top.mode=='exit'
        game.scenes.top._finish()
        assert game.save['level']=='desktop' and 'chat_v3_movie_exit' in game.save['flags']
    finally:pygame.quit()
