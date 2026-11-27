"""Recorrido del Explorador por teclado, incluidas bifurcación y vuelta por atajo."""
import os,sys,tempfile
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame


def run(game=None):
    own=game is None
    if own:
        os.environ['NULL_SAVE_DIR']=tempfile.mkdtemp(prefix='null_explorer_route_')
        from general.core.game import Game
        game=Game()
    from general.scenes.levels import open_level
    level=open_level(game,'explorer');game.scenes.replace(level)
    held=set(game.input._keys);tick=0;jump_until=0
    def frame(keys):
        nonlocal held,tick
        events=[pygame.event.Event(pygame.KEYUP,key=k) for k in held-keys]
        events += [pygame.event.Event(pygame.KEYDOWN,key=k) for k in keys-held]
        game.input.update(events);game.scenes.update(1/60);held=keys;tick+=1
        assert not level.player.dead,('muerte',level.room,level.player.rect)
    def finish_movie():
        from niveles._12_explorador.cinematicas.explorer_cinematic_scene import ExplorerCinematicScene
        if isinstance(game.scenes.top,ExplorerCinematicScene):
            frame(set());frame({pygame.K_ESCAPE});frame(set())
    def walk(x,bottom=288):
        nonlocal jump_until
        room=level.rooms[level.room];target=room.x+x;floor=room.y+bottom
        for _ in range(1800):
            if game.scenes.top is not level:return
            p=level.player;dx=target-p.rect.centerx
            if abs(dx)<=3 and p.on_ground and abs(p.rect.bottom-floor)<=1:return
            direction=1 if dx>0 else -1
            keys={pygame.K_d if dx>0 else pygame.K_a} if abs(dx)>3 else set()
            ahead=p.rect.move(direction*28,3).inflate(8,4)
            obstacle=level.tilemap.tiles_in('hazards',ahead)
            climb=p.rect.bottom>floor+2 and abs(dx)<92
            if p.on_ground and (obstacle or climb) and tick>jump_until+3:jump_until=tick+28
            if tick<jump_until:keys.add(pygame.K_SPACE)
            frame(keys)
        raise AssertionError(('atasco',level.room,level.player.rect,x,bottom))
    def portal(target,steps=()):
        for x,bottom in steps:walk(x,bottom)
        obj=next(p for p in level.portals if p.properties['room']==level.room and p.properties['target']==target)
        bounds=level.rooms[level.room]
        walk(obj.rect.centerx-bounds.x,obj.rect.bottom-bounds.y)
        frame({pygame.K_w});frame(set())
        assert level.room==target,(level.room,target)
    try:
        finish_movie()
        for _ in range(8):frame(set())
        portal('descargas');portal('proyecto');portal('documentos');portal('inicio')
        portal('documentos')
        portal('proyecto',((280,256),(432,224)))
        portal('versiones',((280,256),(416,224),(528,192)))
        portal('origen')
        walk(280,256);walk(416,224);walk(444,224)
        frame({pygame.K_w});frame(set())
        finish_movie()
        for _ in range(3):
            boss=level.indexador
            route=next(rect for rect,orphan in level.index_routes() if orphan)
            walk(route.centerx-level.rooms['origen'].x)
            # Espera recuperación y fija la referencia huérfana con input normal.
            for _ in range(600):
                if boss.state=='idle':break
                frame(set())
            frame({pygame.K_w});frame(set())
            assert boss.orphan
            # Salto por encima del autómata al pasar; el destino queda fijo.
            direction=pygame.K_d if route.centerx<boss.rect.centerx else pygame.K_a
            for _ in range(26):frame({direction,pygame.K_SPACE})
            for _ in range(180):
                if boss.state=='exposed':break
                frame(set())
            hp=boss.hp
            for n in range(300):
                dx=boss.rect.centerx-level.player.rect.centerx
                keys={pygame.K_d if dx>0 else pygame.K_a} if abs(dx)>12 else set()
                if n%20<10:keys.add(pygame.K_j)
                frame(keys)
                if boss.hp<hp:break
            assert boss.hp<hp,('no golpe',boss.state,level.player.rect,boss.rect)
            finish_movie()
        assert level.word_done
        portal('versiones')
        portal('inicio',((224,256),(336,224)))
        walk(48)
        assert 'explorer_v2_route_done' in game.save['flags']
        assert not any(game.debug.values())
        game.input.update([pygame.event.Event(pygame.KEYUP,key=key) for key in held])
        result=('explorer',tick,level.player.hp)
        print(result,flush=True)
        return result
    finally:
        if own:pygame.quit()


if __name__=='__main__':run()
