import pygame
from general.core.game import Game
from general.scenes.levels import open_level
from niveles._12_explorador.escena import ExplorerScene


def test_explorer_uses_rooms_and_real_branch_instead_of_campaign_gates():
    game=Game()
    try:
        level=open_level(game,'explorer')
        assert isinstance(level,ExplorerScene)
        assert level.room=='inicio' and len(level.rooms)==6
        assert {p.properties['target'] for p in level.portals if p.properties['room']=='inicio'}=={'documentos','descargas'}
        assert not any(o.type=='campaign_node' for o in level.tilemap.objects)
        assert not level.word_done
        assert level.draw_presentation(game.presentation)
    finally:pygame.quit()


def interact(game,level,obj):
    level.player.rect.midbottom=obj.rect.midbottom
    level.player.pos.update(level.player.rect.topleft)
    game.input._pressed={'interact'}
    level._puzzles()
    game.input._pressed.clear()


def test_nested_route_backtracking_and_checkpoint_survive_retry_and_reload():
    game=Game()
    try:
        level=open_level(game,'explorer')
        for target in ('documentos','proyecto','versiones','origen'):
            portal=next(p for p in level.portals if p.properties['room']==level.room and p.properties['target']==target)
            interact(game,level,portal)
            assert level.room==target
            assert level.camera.bounds==level.rooms[target]
            assert level.rooms[target].contains(level.player.rect)
        interact(game,level,level.origin_document)
        assert not level.word_done
        game.scenes.top._finish()
        assert level.indexador and not level.word_done
        # El combate se prueba por teclado abajo; aquí se comprueba la persistencia del desenlace.
        level.indexador.alive=False
        level._on_enemy_killed(level.indexador)
        game.scenes.top._finish()
        assert level.word_done and 'explorer_v2_origin' in game.save['flags']
        level.retry()
        assert level.room=='origen' and level.word_done
        level=open_level(game,'explorer')
        assert level.room=='origen' and level.word_done
        for target in ('versiones','inicio'):
            portal=next(p for p in level.portals if p.properties['room']==level.room and p.properties['target']==target)
            interact(game,level,portal)
            assert level.room==target
        assert level.path==['inicio']
    finally:pygame.quit()


def test_old_and_malformed_saves_keep_unlocks_but_cannot_skip_new_route():
    game=Game()
    try:
        game.save['flags']=['explorer_node_0','explorer_node_1','explorer_done','explorer_v2_path:inicio/noexiste']
        level=open_level(game,'explorer')
        assert level.room=='inicio' and not level.word_done
        assert 'explorer_done' in game.save['flags']
        assert level.tilemap.solids_in(level.player.rect)==[]
    finally:pygame.quit()


def test_return_shortcut_is_locked_until_origin_and_pause_freezes_room():
    from general.scenes.pause_scene import PauseScene
    game=Game()
    try:
        level=open_level(game,'explorer');game.scenes.replace(level)
        for target in ('documentos','proyecto','versiones'):
            p=next(p for p in level.portals if p.properties['room']==level.room and p.properties['target']==target)
            interact(game,level,p)
        shortcut=next(p for p in level.portals if p.properties['room']=='versiones' and p.properties['target']=='inicio')
        interact(game,level,shortcut)
        assert level.room=='versiones' and not level.word_done
        game.scenes.push(PauseScene(game,level))
        before=(level.time,level.player.rect.copy(),level.path[:])
        level.update(3)
        assert before==(level.time,level.player.rect,level.path)
    finally:pygame.quit()


def test_keyboard_route_completes_branch_and_releases_keys_for_next_level():
    from tools.verify_explorer_route import run
    game=Game()
    try:
        game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_d)])
        result=run(game)
        assert result[0]=='explorer' and result[2]>0
        assert not game.input._keys
        assert 'explorer_v2_route_done' in game.save['flags']
        assert 'explorer_done' in game.save['flags']
    finally:pygame.quit()
