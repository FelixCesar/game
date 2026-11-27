"""Ensayo del duelo mediante eventos de teclado; sin modificar vida ni posición."""
import pygame


def fight(game,level,capture=None):
    held=set(game.input._keys)
    for tick in range(3600):
        keys=set();scene=game.scenes.top
        if scene is level:
            if 'youtube_done' in game.save['flags']:return tick,level.player.hp
            boss=level.ghost
            if boss is None:raise AssertionError('El duelo no está preparado')
            player=level.player
            if boss.state=='listen':
                if tick%2==0:
                    if level.selected_signal!=boss.audible_tab:keys.add(pygame.K_e)
                    else:keys.add(pygame.K_w)
            elif boss.state=='muted':
                if player.rect.centerx<638:keys.add(pygame.K_d)
                elif player.rect.centerx>642:keys.add(pygame.K_a)
                if tick%16==0:keys.add(pygame.K_x)
            elif boss.turn%2 and boss.state=='warn' and boss.clock>.95:
                keys.add(pygame.K_SPACE)
            elif not boss.turn%2 and (boss.state=='attack' or boss.clock>.65):
                keys.add(pygame.K_d if boss.target.centerx<480 else pygame.K_a)
        events=[pygame.event.Event(pygame.KEYUP,key=k) for k in held-keys]
        events.extend(pygame.event.Event(pygame.KEYDOWN,key=k) for k in keys-held)
        game.input.update(events);held=keys;game.scenes.update(1/60)
        assert not level.player.dead,('muerto',tick,level.player.rect)
        if capture:capture(game.scenes.top,tick)
    raise AssertionError(('combate sin resolver',level.ghost.hp,level.ghost.state))
