"""Intento de salida y duelo de nueve aperturas con teclado normal."""
import os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame


def run(game=None,capture=None):
    own=game is None
    if own:
        os.environ['NULL_SAVE_DIR']=tempfile.mkdtemp(prefix='null_threshold_')
        from general.core.game import Game
        game=Game()
    from general.scenes.levels import open_level
    level=open_level(game,'root');game.scenes.replace(level)
    held=set(game.input._keys);phases=set()
    try:
        for tick in range(7200):
            keys=set()
            if level.word_done and 'home' in game.save['endings']:
                assert phases=={1,2,3} and not any(game.debug.values())
                result=('root',tick,level.player.hp);print(result,flush=True);return result
            if game.scenes.top is level:
                if level.word_done:
                    level._go('credits')
                    continue
                boss=level.cursor;player=level.player;phases.add(boss.phase)
                if boss.state=='recover':
                    goal=boss.rect.left-10 if player.rect.centerx<boss.rect.centerx else boss.rect.right+10
                    dx=goal-player.rect.centerx
                    if abs(dx)>2:keys.add(pygame.K_d if dx>0 else pygame.K_a)
                    # Mirar hacia Cursor antes de iniciar el tajo.
                    if abs(dx)<=2:
                        if player.facing!=(1 if player.rect.centerx<boss.rect.centerx else -1):
                            keys.add(pygame.K_d if player.rect.centerx<boss.rect.centerx else pygame.K_a)
                        elif tick%12==0:keys.add(pygame.K_x)
                elif boss.phase==2 and (boss.state=='attack' or boss.clock>.9):
                    keys.update((pygame.K_SPACE,pygame.K_a if boss.turn%2==0 else pygame.K_d))
                elif boss.phase!=2 and (boss.state=='attack' or boss.clock>.6):
                    target=boss.target
                    goal=target.left-12 if target.left>40 else target.right+12
                    dx=goal-player.rect.centerx
                    if abs(dx)>2:keys.add(pygame.K_d if dx>0 else pygame.K_a)
            events=[pygame.event.Event(pygame.KEYUP,key=k) for k in held-keys]
            events.extend(pygame.event.Event(pygame.KEYDOWN,key=k) for k in keys-held)
            game.input.update(events);held=keys;game.scenes.update(1/60)
            assert not level.player.dead,('muerto',tick,level.cursor.phase,level.cursor.hp,level.player.rect)
            if capture and (game.scenes.top is level or getattr(game.scenes.top,'level',None) is level):
                capture(game.scenes.top,tick)
        raise AssertionError(('sin resolver',level.cursor.hp,level.cursor.state))
    finally:
        game.input.update([pygame.event.Event(pygame.KEYUP,key=k) for k in held])
        if own:pygame.quit()


if __name__=='__main__':run()
