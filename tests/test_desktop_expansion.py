from general.core.resources import map_path
import pygame
from general.core.game import Game
from niveles._08_word.escena import WordScene
from niveles._09_excel.escena import ExcelScene
from general.world.tilemap import Tilemap
import settings as s


def test_apps_are_longer_and_excel_is_vertical():
    game=Game()
    word=WordScene(game);excel=ExcelScene(game)
    assert word.tilemap.cols>=280 and len(word.seals)==3
    assert excel.tilemap.rows>=120 and excel.tilemap.cols==30
    assert len(excel.gates)==3
    assert not isinstance(excel,WordScene)
    assert Tilemap.from_tmx(map_path('notepad.tmx')).rows>=120
    assert s.SIN_CONEXION_AVANCE_AUTOMATICO_TIEMPO>=90
    pygame.quit()


def test_word_revision_removes_real_wall_and_survives_retry():
    game=Game();level=WordScene(game)
    seal=level.seals[0]
    assert level.tilemap.layers['solid'][10][seal.gate_col]
    level.player.sword_rect=lambda:seal.rect.copy()
    level._puzzles()
    assert not level.tilemap.layers['solid'][10][seal.gate_col]
    level._load()
    assert not level.tilemap.layers['solid'][10][seal.gate_col]
    pygame.quit()


def test_excel_gate_requires_correct_calculation_and_survives_retry():
    game=Game();level=ExcelScene(game)
    gate=level.gates[0]
    wrong=next(c for c in gate.choices if c.value!=gate.total)
    level.player.sword_rect=lambda:wrong.rect.copy()
    level._puzzles()
    assert not gate.solved
    from niveles._08_word.enemigos.correction_stamp import CorrectionStamp
    pulse=next(e for e in level.enemies if isinstance(e,CorrectionStamp))
    assert pulse.area.top>=gate.row*16+16 and pulse.attack_rect() is None
    pulse.update(1.1,None,None)
    assert pulse.attack_rect().bottom>gate.choices[0].rect.top
    level.choice_timer.stop();level.player.hit_ids.clear()
    right=next(c for c in gate.choices if c.value==gate.total)
    level.player.sword_rect=lambda:right.rect.copy()
    level._puzzles()
    assert gate.solved and not level.tilemap.layers['solid'][gate.row][10]
    level._load()
    assert level.gates[0].solved
    pygame.quit()


def test_excel_missing_art_keeps_visible_formula_controls(monkeypatch):
    from niveles._09_excel.arte.excel_art import ExcelArt
    game=Game();level=ExcelScene(game)
    monkeypatch.setattr(ExcelArt,'__init__',lambda *args:(_ for _ in ()).throw(OSError('missing')))
    assert not level.draw_presentation(game.presentation)
    before=level.player.rect.copy()
    level.draw(game.surface)
    assert level.player.rect==before and pygame.surfarray.array3d(game.surface).std()>0
    pygame.quit()
