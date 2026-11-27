import pygame
import pytest
from general.core.game import Game
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.jefes.ref_cell import RefCell
from niveles._09_excel.arte.excel_art import ExcelArt


@pytest.mark.parametrize('hp',(4,3,2,1))
def test_announced_columns_are_exactly_the_spawned_danger_areas(hp):
    game=Game();level=ExcelScene(game);boss=level.bosses[0]
    boss.activate();boss.hp=hp;boss.state='warn';boss.timer.stop()
    columns=boss.attack_columns
    boss.update(.01,level.player,level.tilemap)
    assert [e.area.x for e in boss.spawned]==[64+index*112 for index in columns]
    assert len(columns)==(3 if hp==1 else 2)
    pygame.quit()


def test_formula_tracks_selected_reference_without_revealing_other_cell():
    boss=RefCell(384,128,{})
    assert ExcelArt.reference_formula(boss)=='fx SUMA(dos celdas) = 5'
    boss.activate();boss.state='review';boss.connect(0)
    assert ExcelArt.reference_formula(boss)=='fx SUMA(A1; ?) = 5'
    assert boss.selected=={0}


@pytest.mark.parametrize('reduced',(False,True))
def test_reference_render_is_read_only_for_selection_timers_and_cells(reduced):
    game=Game();game.save['options']['reduce_effects']=reduced
    level=ExcelScene(game);level.camera.bounds=level.camera_locks[0]
    level.player.rect.midbottom=(130,224);level.camera.update(level.player.rect,0,snap=True)
    boss=level.bosses[0];boss.activate();boss.state='review';boss.connect(0)
    before=(boss.selected.copy(),boss.timer.remaining,level.player.rect.copy(),[c.rect.copy() for c in level.choices])
    assert level.draw_presentation(game.presentation)
    assert before==(boss.selected,boss.timer.remaining,level.player.rect,[c.rect for c in level.choices])
    pygame.quit()



def test_excel_exit_has_distinct_locked_and_open_art_without_moving_zone():
    game=Game();art=ExcelArt(game.assets,'hombre');rect=pygame.Rect(40,80,32,64)
    frames=[];before=rect.copy()
    for boss in (object(),None):
        image=pygame.Surface((120,180),pygame.SRCALPHA)
        art._draw_exit(image,rect,boss)
        assert rect==before and rect.contains(image.get_bounding_rect())
        frames.append(pygame.image.tobytes(image,'RGBA'))
    assert frames[0]!=frames[1]
    pygame.quit()
