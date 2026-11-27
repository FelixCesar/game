"""Word: páginas reales de colisión, erratas, desbloqueo y progreso."""
import pygame
import pytest
from general.core.game import Game
from niveles._08_word.escena import WordScene
from niveles._08_word.jefes.autocorrector import Autocorrector
from niveles._08_word.arte.word_platforms import MovingPage
from general.world.tilemap import MapObject

def hit(level, choice):
    level.player.hit_ids.clear()
    level.player.sword_rect = lambda: choice.rect.copy()
    level._puzzles()
    del level.player.sword_rect
    level.choice_timer.stop()

def test_page_motion_is_dt_independent_and_part_of_collision():
    obj = MapObject('moving_page', '', pygame.Rect(320, 192, 64, 8), {'distance': 112, 'period': 4})
    page = MovingPage(obj)
    other = MovingPage(obj)
    page.update(1)
    for _ in range(10):
        other.update(0.1)
    assert page.rect == other.rect and page.rect.x > 320
    game = Game()
    level = WordScene(game)
    page = level.pages[0]
    assert page.rect in level.tilemap.tiles_in('platforms', page.rect)
    level.player.rect.midbottom = (page.rect.centerx, page.rect.top)
    level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground = True
    before = level.player.rect.x
    level._move_pages(0.5)
    assert level.player.rect.x > before and level.player.rect.bottom == page.rect.top
    pygame.quit()

def test_correct_words_do_not_hurt_boss_and_five_typos_unlock_exit():
    game = Game()
    level = WordScene(game)
    game.scenes.push(level)
    boss = level.bosses[0]
    assert isinstance(boss, Autocorrector)
    boss.activate()
    boss.state = 'review'
    hit(level, level.choices[0])
    assert boss.hp == 5 and 'correcta' in level.banner_text
    for expected in (4, 3, 2, 1, 0):
        boss.state = 'review'
        hit(level, level.choices[boss.typo_index])
        assert boss.hp == expected
    assert not boss.alive
    level._on_enemy_killed(boss)
    assert 'word_done' in game.save['flags'] and (not level.bosses)
    pygame.quit()

@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_native_word_render_keeps_geometry_and_choice_labels(character: str, reduced: bool):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = WordScene(game)
    boxes = [item.rect.copy() for item in (level.player, *level.pages, *level.choices, *level.enemies)]
    assert level.draw_presentation(game.presentation)
    assert boxes == [item.rect for item in (level.player, *level.pages, *level.choices, *level.enemies)]
    assert level.word_art is not False
    assert len(level.choices) == 3 and len(level.pages) >= 3 and (sum(p.kind == 'fragment' for p in level.pickups) == 3)
    pygame.quit()

def test_word_locked_until_chrome_and_completion_is_saved():
    from niveles._05_escritorio.escena import DesktopScene
    from general.core import save
    game = Game()
    desktop = DesktopScene(game)
    icon = next((icon for icon in desktop.icons if icon.key == 'word'))
    assert desktop._locked(icon)
    game.save['flags'].append('offline_done')
    assert not desktop._locked(icon) and desktop._guide_target().key == 'word'
    assert save.write(game.save)
    restored = Game()
    desktop = DesktopScene(restored)
    assert not desktop._locked(next((icon for icon in desktop.icons if icon.key == 'word')))
    pygame.quit()

def test_autocorrector_poses_keep_eye_and_base_alignment():
    game = Game()
    level = WordScene(game)
    level.draw_presentation(game.presentation)
    art = level.word_art
    depths = [(frame.get_height() - pivot.y) * 54 / art.reference for frame, pivot in zip(art.frames, art.pivots)]
    assert max(depths) - min(depths) < 2
    assert all((27 < depth < 33 for depth in depths))
    pygame.quit()

def test_drop_through_does_not_carry_player_and_pause_freezes_pages():
    from general.scenes.pause_scene import PauseScene
    game = Game()
    level = WordScene(game)
    game.scenes.push(level)
    page = level.pages[0]
    level.player.rect.midbottom = (page.rect.centerx, page.rect.top)
    level.player.pos.update(level.player.rect.topleft)
    level.player.on_ground = True
    level.player.drop_through.start()
    before = level.player.rect.copy()
    level._move_pages(0.5)
    assert level.player.rect == before
    pages = [page.rect.copy() for page in level.pages]
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    level.update(1 / 60)
    assert isinstance(game.scenes.top, PauseScene)
    assert pages == [page.rect for page in level.pages]
    pygame.quit()

def test_projectiles_expire_and_sword_does_not_directly_damage_boss():
    from niveles._08_word.enemigos.correction_mark import CorrectionMark
    game = Game()
    level = WordScene(game)
    boss = level.bosses[0]
    assert not boss.can_be_hit(level.player)
    boss.take_hit(10)
    assert boss.hp == 5
    mark = CorrectionMark((100, 100), (-1, 0))
    mark.update(6, level.player, level.tilemap)
    assert not mark.alive
    mark = CorrectionMark((100, 100), (-1, 0))
    mark.take_hit(1)
    assert not mark.alive
    pygame.quit()

def test_retry_restores_pages_puzzle_and_checkpoint():
    game = Game()
    level = WordScene(game)
    level.checkpoint = level.checkpoints[1].respawn_point
    level.pages[0].update(1)
    level.bosses[0].submit_typo()
    level._load()
    assert level.pages[0].time == 0 and level.bosses[0].hp == 5
    assert level.player.rect.topleft == tuple((round(value) for value in level.checkpoint))
    assert not level.choice_timer.active
    pygame.quit()

@pytest.mark.parametrize('props', ({'period': 0}, {'period': float('nan')}, {'distance': float('inf')}, {'axis': 'z'}))
def test_invalid_page_metadata_is_rejected(props):
    with pytest.raises(ValueError):
        MovingPage(MapObject('moving_page', '', pygame.Rect(320, 192, 64, 8), props))
