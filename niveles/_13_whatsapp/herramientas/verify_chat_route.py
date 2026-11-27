"""Ascenso de WhatsApp con entradas de teclado normales y partida aislada."""
import os
import sys
import tempfile
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import pygame


def run(game=None,capture=None):
    own=game is None
    if own:
        os.environ['NULL_SAVE_DIR']=tempfile.mkdtemp(prefix='null_chat_route_')
        from general.core.game import Game
        game=Game()
    from general.scenes.levels import open_level
    level=open_level(game,'whatsapp');game.scenes.replace(level)
    held=set(game.input._keys);ticks=0;boss_jump_until=0

    def frame(keys):
        nonlocal held,ticks,boss_jump_until
        keys=set(keys)
        boss=level.group
        if game.scenes.top is level and boss and boss.alive:
            if boss.state in ('warn','attack'):
                if boss.target.h<=12:
                    remaining=(boss.WARNING-boss.clock if boss.state=='warn' else -boss.clock)
                    remaining+=boss.ATTACK*(592-level.player.rect.centerx)/560
                    if 0<remaining<.18 and level.player.on_ground:boss_jump_until=ticks+30
                elif (boss.state=='attack' or boss.clock>.75) and boss.target.inflate(50,0).colliderect(level.player.rect):
                    keys.discard(pygame.K_a);keys.discard(pygame.K_d)
                    keys.add(pygame.K_a if level.player.rect.centerx<=boss.target.centerx else pygame.K_d)
            if ticks<boss_jump_until:keys.add(pygame.K_SPACE)
        events=[pygame.event.Event(pygame.KEYUP,key=k) for k in held-keys]
        events.extend(pygame.event.Event(pygame.KEYDOWN,key=k) for k in keys-held)
        game.input.update(events);game.scenes.update(1/60);held=keys;ticks+=1
        if capture is not None and game.scenes.top is level:capture(level,ticks)
        assert not level.player.dead,('muerto',level.player.rect,ticks)

    def walk(x,bottom):
        if os.environ.get('NULL_ROUTE_TRACE'):
            print('tramo',x,bottom,'desde',level.player.rect,'vida',level.player.hp,flush=True)
        jump_until=0
        for _ in range(1800):
            if game.scenes.top is not level:return
            player=level.player;dx=x-player.rect.centerx
            if abs(dx)<=3 and player.on_ground and abs(player.rect.bottom-bottom)<=1:
                frame(set());return
            keys={pygame.K_d if dx>0 else pygame.K_a} if abs(dx)>3 else set()
            incoming=any(w.hitbox and w.hitbox.inflate(40,5).colliderect(player.rect)
                         for w in level.waves)
            climb=player.rect.bottom>bottom+2 and abs(dx)<94
            if player.on_ground and (climb or incoming) and ticks>jump_until+3:
                jump_until=ticks+30
            if ticks<jump_until:keys.add(pygame.K_SPACE)
            frame(keys)
        raise AssertionError(('atasco',x,bottom,level.player.rect))

    def cite():
        frame({pygame.K_w});frame(set())

    def finish_movies():
        from niveles._13_whatsapp.cinematicas.chat_cinematic_scene import ChatCinematicScene
        while isinstance(game.scenes.top,ChatCinematicScene):
            frame(set());frame({pygame.K_ESCAPE});frame(set())

    try:
        finish_movies()
        for _ in range(8):frame(set())
        walk(144,1088);cite()
        for point in ((240,1056),(304,1024),(400,992),(496,960),(416,928)):
            walk(*point)
        cite()  # Copia: rama recuperable y ruido; no concede el original.
        assert level.conversation.noise and 'name' not in level.conversation.verified
        for point in ((352,896),(288,864),(224,832),(128,832)):walk(*point)
        cite()
        assert not level.conversation.noise
        for point in ((240,800),(304,768),(368,736),(432,704),
                      (496,672),(416,640),(480,608),(544,576),(480,544)):
            walk(*point)
        cite()
        for point in ((416,512),(352,480),(288,448),(224,416),(160,384),(128,384)):
            walk(*point)
        cite();finish_movies()
        assert level.group and level.group.active and not level.word_done
        for _ in range(3):
            boss=level.group
            card=next(rect for ident,rect in boss.cards() if ident==boss.expected)
            walk(card.centerx,288)
            for n in range(900):
                if boss.state=='rest':break
                frame(set())
            walk(card.centerx,288);cite()
            assert boss.state=='exposed'
            health=boss.hp
            for n in range(300):
                dx=boss.rect.centerx-level.player.rect.centerx
                keys={pygame.K_d if dx>0 else pygame.K_a}
                if n%20<10:keys.add(pygame.K_j)
                frame(keys)
                if boss.hp<health:break
            assert boss.hp<health,('sin golpe',boss.state,level.player.rect)
            finish_movies()
        assert level.word_done
        walk(64,288);finish_movies()
        assert level.ROUTE_FLAG in game.save['flags']
        assert 'whatsapp_done' in game.save['flags']
        assert not any(game.debug.values())
        result=('whatsapp',ticks,level.player.hp)
        print(result,flush=True)
        return result
    finally:
        game.input.update([pygame.event.Event(pygame.KEYUP,key=k) for k in held])
        if own:pygame.quit()


if __name__=='__main__':run()
