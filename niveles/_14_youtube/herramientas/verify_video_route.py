"""Tres pestañas con teclado normal: detener, abordar, reanudar y saltar del vídeo."""
import os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame


def run(game=None,capture=None):
    own=game is None
    if own:
        os.environ['NULL_SAVE_DIR']=tempfile.mkdtemp(prefix='null_video_route_')
        from general.core.game import Game
        game=Game()
    from general.scenes.levels import open_level
    level=open_level(game,'youtube');game.scenes.replace(level)
    if getattr(game.scenes.top,'mode',None)=='entry':
        for _ in range(511):game.input.update([]);game.scenes.update(1/60)
    held=set(game.input._keys);ticks=0

    def frame(keys=()):
        nonlocal held,ticks
        keys=set(keys)
        events=[pygame.event.Event(pygame.KEYUP,key=k) for k in held-keys]
        events.extend(pygame.event.Event(pygame.KEYDOWN,key=k) for k in keys-held)
        game.input.update(events);game.scenes.update(1/60);held=keys;ticks+=1
        assert not level.player.dead,('muerto',level.tab,level.player.rect)
        if capture is not None and game.scenes.top is level:capture(level,ticks)

    def press(key):frame({key});frame()

    def go(x,bottom,*,jump=False):
        for _ in range(8):frame()
        until=0;launched=False
        for _ in range(1800):
            if game.scenes.top is not level:return
            p=level.player;dx=x-p.rect.centerx
            if abs(dx)<=3 and p.on_ground and p.rect.bottom==bottom:
                frame();return
            keys={pygame.K_d if dx>0 else pygame.K_a} if abs(dx)>3 else set()
            if p.on_ground and ((jump and not launched) or (p.rect.bottom>bottom+2 and abs(dx)<94)) and ticks>until+3:
                until=ticks+32;launched=True
            if ticks<until:keys.add(pygame.K_SPACE)
            frame(keys)
        raise AssertionError(('atasco',level.tab,x,bottom,p.rect))

    def wait(condition):
        for _ in range(1800):
            if condition():return
            frame()
        raise AssertionError(('espera',level.tab,level.player.rect,level.playback.reserve))

    def pause(value):
        if level.playback.paused==value:return
        if value:wait(lambda:level.playback.cooldown<=0)
        press(pygame.K_t)
        assert level.playback.paused==value

    def prepare():
        pause(False)
        wait(lambda:level.playback.reserve>=2.95 and level.playback.cooldown<=0)

    def capture_frame():
        from niveles._14_youtube.mapas.video_map import FLAGS
        pause(True);press(pygame.K_w)
        assert FLAGS[level.tab] in game.save['flags']

    try:
        for _ in range(8):frame()
        go(160,320);go(176,320)
        prepare();p=level.tilemap.moving[0]
        wait(lambda:288<=p.rect.top<=320);pause(True)
        go(240,p.rect.top,jump=True);pause(False)
        wait(lambda:p.rect.top<=232);pause(True)
        go(288,p.rect.top);go(352,224,jump=True);pause(False)
        for point in ((400,224,False),(464,192,True),(496,192,False),(560,160,True),
                      (608,160,False),(656,160,False),(736,192,True),(800,192,False)):
            go(point[0],point[1],jump=point[2])
        capture_frame();go(848,192);press(pygame.K_w)
        assert level.tab=='anuncio'
        go(160,672);go(192,640);go(256,608);go(288,608)
        prepare();p=level.tilemap.moving[0]
        wait(lambda:p.rect.left<=320);pause(True)
        go(p.rect.left+28,576,jump=True);pause(False)
        wait(lambda:p.rect.left>=416);pause(True)
        go(496,544,jump=True);pause(False)
        for point in ((432,512),(352,480),(288,448),(224,416),(192,416)):go(*point)
        prepare();p=level.tilemap.moving[1]
        wait(lambda:p.rect.top>=378);pause(True)
        go(144,p.rect.top,jump=True);pause(False)
        wait(lambda:p.rect.top<=296);pause(True)
        go(208,288,jump=True);pause(False)
        for point in ((272,288),(320,256),(352,256),(416,224),(448,224),(512,192),(528,192)):go(*point)
        capture_frame();go(576,192);press(pygame.K_w)
        assert level.tab=='directo'
        go(248,480);go(320,448,jump=True);go(384,448)
        prepare();p=level.tilemap.moving[0]
        wait(lambda:p.rect.top>=412);pause(True)
        go(432,p.rect.top,jump=True);pause(False)
        wait(lambda:p.rect.top<=264);pause(True)
        go(464,p.rect.top);go(528,256,jump=True);pause(False)
        for point in ((608,256),(656,256),(704,224),(640,192),(576,160),(544,160)):go(*point)
        capture_frame();assert level.word_done
        go(592,160)
        assert level.ROUTE_FLAG in game.save['flags'] and not any(game.debug.values())
        result=('youtube',ticks,level.player.hp);print(result,flush=True);return result
    finally:
        game.input.update([pygame.event.Event(pygame.KEYUP,key=k) for k in held])
        if own:pygame.quit()


if __name__=='__main__':run()
