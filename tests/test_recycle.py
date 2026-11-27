import pygame
import pytest
from general.core import save
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene
from niveles._05_escritorio.escena import DesktopScene


def start():
    game=Game();game.save['flags']=['desktop_intro','excel_done'];level=RecycleScene(game)
    game.scenes.push(level);return game,level


def restore(game,level,index):
    archive=level.archives[index]
    level.player.rect.midbottom=(archive.rect.centerx,224)
    level.player.pos.update(level.player.rect.topleft);level.player.on_ground=True
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)])
    for _ in range(60):game.scenes.update(1/60)
    game.input.update([pygame.event.Event(pygame.KEYUP,key=pygame.K_w)])


def test_recycle_unlocks_after_excel_and_has_three_persistent_restorations():
    game=Game();game.save['flags']=['desktop_intro'];hub=DesktopScene(game)
    icon=next(i for i in hub.icons if i.key=='recycle_bin');assert hub._locked(icon)
    game.save['flags'].append('excel_done');assert not hub._locked(icon)
    assert hub._guide_target() is icon
    game.scenes.push(hub);hub._open(icon);game.scenes.top._finish();level=game.scenes.top
    assert isinstance(level,RecycleScene) and len(level.archives)==3 and not level.word_done
    for index in range(3):restore(game,level,index)
    assert level.word_done
    assert all(not level.tilemap.layers['solid'][10][a.gate_col] for a in level.archives)
    reloaded=RecycleScene(game);assert reloaded.word_done
    assert all(a.restored for a in reloaded.archives)
    assert all(f'recycle_restored_{i}' in save.load()['flags'] for i in range(3))
    level._go('desktop');assert game.scenes.top is level and not level.exit_open
    boss=level.bosses[0];boss.hp=0;boss.alive=False;level._on_enemy_killed(boss)
    game.scenes.top._finish()
    assert game.scenes.top is level
    level._go('desktop');game.scenes.top._finish()
    assert isinstance(game.scenes.top,DesktopScene)
    assert 'recycle_route_done' in save.load()['flags'] and 'recycle_done' in save.load()['flags']
    pygame.quit()


def test_releasing_restore_or_leaving_resets_partial_progress_and_exit_stays_locked():
    game,level=start();archive=level.archives[0]
    level.player.rect.midbottom=(archive.rect.centerx,224);level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground=True;game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)])
    for _ in range(18):game.scenes.update(1/60)
    assert 0<level.restore_progress<level.RESTORE_TIME
    game.input.update([pygame.event.Event(pygame.KEYUP,key=pygame.K_w)]);game.scenes.update(1/60)
    assert level.restore_progress==0 and not archive.restored
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)])
    for _ in range(6):game.scenes.update(1/60)
    assert level.restore_progress>0
    level.player.rect.x+=100;level.player.pos.update(level.player.rect.topleft)
    game.scenes.update(1/60);assert level.restore_progress==0
    level._go('desktop');assert game.scenes.top is level
    pygame.quit()


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
def test_recycle_native_render_preserves_geometry(character,reduced):
    game,level=start();game.save['character']=character;game.save['options']['reduce_effects']=reduced
    before=(level.player.rect.copy(),level.player.hp,[a.rect.copy() for a in level.archives])
    assert level.draw_presentation(game.presentation)
    assert before==(level.player.rect,level.player.hp,[a.rect for a in level.archives])
    assert len(level.recycle_art.frames)==8
    pygame.quit()



def test_failed_restore_save_is_reported_and_pause_does_not_advance_progress(monkeypatch):
    game,level=start();archive=level.archives[0]
    level.player.rect.midbottom=(archive.rect.centerx,224);level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground=True;game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_w)])
    for _ in range(12):game.scenes.update(1/60)
    progress=level.restore_progress
    game.input.update([pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE)])
    game.scenes.update(1/60);game.input.update([]);game.scenes.update(.5)
    assert level.restore_progress==progress
    game.scenes.pop();game.input.update([pygame.event.Event(pygame.KEYUP,key=pygame.K_ESCAPE)])
    monkeypatch.setattr(save,'write',lambda data:False)
    for _ in range(50):game.scenes.update(1/60)
    assert archive.restored and 'no se pudo guardar' in level.banner_text
    pygame.quit()


def test_missing_recycle_art_has_visible_restore_controls(monkeypatch):
    from niveles._10_papelera.arte.recycle_art import RecycleArt
    game,level=start()
    monkeypatch.setattr(RecycleArt,'__init__',lambda *args:(_ for _ in ()).throw(OSError('missing')))
    assert not level.draw_presentation(game.presentation)
    level.draw(game.surface)
    assert pygame.surfarray.array3d(game.surface).std()>0
    pygame.quit()



def test_shredder_teeth_are_visible_above_bottom_toolbar():
    game,level=start();assert level.draw_presentation(game.presentation)
    scale=game.presentation.get_width()//480
    pixels=pygame.surfarray.array3d(game.presentation)[400*scale:448*scale,240*scale:255*scale]
    assert ((pixels==(233,183,123)).all(axis=2)).sum()>=100*scale*scale
    pygame.quit()
