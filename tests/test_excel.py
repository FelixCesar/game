import pygame
import pytest
from general.core.game import Game
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.jefes.ref_cell import RefCell


def test_ref_requires_two_different_cells_and_correct_sum():
    boss = RefCell(1700, 176, {})
    boss.activate()
    assert boss.connect(0) == 'locked'
    boss.state = 'review'
    assert boss.connect(0) == 'linked'
    assert boss.connect(0) == 'linked' and boss.hp == 4
    assert boss.connect(2) == 'solved' and boss.hp == 3
    assert not boss.selected
    boss.state = 'review'
    assert boss.connect(0) == 'linked'
    assert boss.connect(2) == 'rejected' and boss.hp == 3
    assert not boss.selected and boss.state == 'warn'


def test_reference_window_expiry_clears_previous_selection():
    game = Game()
    level = ExcelScene(game)
    boss = level.bosses[0]
    boss.activate()
    boss.state = 'review'
    boss.timer.start(.1)
    boss.connect(0)
    boss.update(.2,level.player,level.tilemap)
    assert not boss.selected and not boss.can_answer
    pygame.quit()


def test_excel_unlocks_only_after_word_and_completion_returns_hub():
    from niveles._05_escritorio.escena import DesktopScene
    from general.scenes.levels import open_level
    game = Game()
    game.save['flags'].append('desktop_intro')
    hub = DesktopScene(game)
    icon = next(i for i in hub.icons if i.key == 'excel')
    assert hub._locked(icon)
    game.save['flags'].append('word_done')
    assert not hub._locked(icon) and hub._guide_target() is icon
    assert isinstance(open_level(game,'excel'),ExcelScene)
    level = ExcelScene(game)
    game.scenes.push(level)
    boss = level.bosses[0]
    boss.hp = 0
    boss.alive = False
    level._on_enemy_killed(boss)
    assert 'excel_done' in game.save['flags'] and not level.bosses
    from niveles._09_excel.cinematicas.excel_ending_scene import ExcelEndingScene
    assert isinstance(game.scenes.top,ExcelEndingScene) and not game.scenes.top.exiting
    game.scenes.top._finish()
    level._go('desktop')
    assert isinstance(game.scenes.top,ExcelEndingScene) and game.scenes.top.exiting
    game.scenes.top._finish()
    assert isinstance(game.scenes.top,DesktopScene)
    assert game.save['level'] == 'desktop'
    pygame.quit()


@pytest.mark.parametrize('character',('hombre','mujer'))
@pytest.mark.parametrize('reduced',(False,True))
def test_excel_graphs_render_and_retry_preserve_checkpoint(character,reduced):
    game=Game()
    game.save['character']=character
    game.save['options']['reduce_effects']=reduced
    level=ExcelScene(game)
    before=level.player.rect.copy(),[p.rect.copy() for p in level.pages]
    assert level.draw_presentation(game.presentation)
    assert before==(level.player.rect,[p.rect for p in level.pages])
    assert len(level.pages)>=3
    level.checkpoint=level.checkpoints[1].respawn_point
    level.pages[0].update(1)
    level._load()
    assert level.pages[0].time==0
    assert level.player.rect.topleft==tuple(round(v) for v in level.checkpoint)
    assert level.bosses[0].hp==4 and not level.bosses[0].selected
    pygame.quit()


def test_every_formula_has_one_distinct_pair_and_saves_only_excel_progress():
    from itertools import combinations
    from general.core import save
    game=Game()
    level=ExcelScene(game)
    game.scenes.push(level)
    boss=level.bosses[0]
    boss.activate()
    for row in range(boss.max_hp):
        pairs=[pair for pair in combinations(range(3),2) if sum(boss.VALUES[row][i] for i in pair)==boss.TOTALS[row]]
        assert len(pairs)==1
        boss.state='review'
        boss.connect(pairs[0][0])
        assert boss.connect(pairs[0][1])=='solved'
    assert not boss.alive
    level._on_enemy_killed(boss)
    flags=save.load()['flags']
    assert 'excel_done' in flags and 'word_done' not in flags and 'word_defeat' not in flags
    from niveles._09_excel.cinematicas.excel_ending_scene import ExcelEndingScene
    assert isinstance(game.scenes.top,ExcelEndingScene)
    game.scenes.top._finish()
    assert game.scenes.top is level
    assert 'excel_defeat' in save.load()['flags'] and 'word_defeat' not in save.load()['flags']
    pygame.quit()


def test_invalid_reference_is_rejected():
    boss=RefCell(1700,176,{})
    with pytest.raises(ValueError):
        boss.connect(3)


def test_excel_pose_anchors_keep_base_alignment():
    game=Game()
    level=ExcelScene(game)
    level.draw_presentation(game.presentation)
    art=level.word_art
    depths=[(f.get_height()-p.y)*54/art.reference for f,p in zip(art.frames,art.pivots)]
    assert max(depths)-min(depths)<2
    pygame.quit()
