import pygame
import pytest

from general.core.game import Game
from niveles._06_bloc.enemigos.loose_letter import LooseLetter
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.arte.letter_art import LetterArt


def test_letter_poses_follow_hop_and_hurt_without_changing_physics():
    enemy = LooseLetter(0, 0, {})
    assert LetterArt.pose(enemy) == 0
    enemy.hop.remaining = .6
    assert LetterArt.pose(enemy) == 0
    enemy.hop.remaining = .1
    assert LetterArt.pose(enemy) == 1
    assert LetterArt.pose(enemy, reduced=True) == 0
    enemy.air_time=.1
    enemy.vel.y = -80
    assert LetterArt.pose(enemy) == 4
    enemy.vel.y = 80
    assert LetterArt.pose(enemy) == 6
    enemy.flash.start()
    assert LetterArt.pose(enemy) == 8
    assert enemy.rect.size == (10, 12) and enemy.hp == 1


@pytest.mark.parametrize('glyph', LooseLetter.GLYPHS)
def test_original_letter_frames_draw_at_native_resolution_with_transparency(glyph):
    game = Game()
    art = LetterArt(game.assets, glyph)
    assert len(art.frames) == 10
    assert all(frame.get_height() > 100 for frame in art.frames)
    image = pygame.Surface((240, 240), pygame.SRCALPHA)
    rect = pygame.Rect(30, 30, 10, 12)
    art.draw(image, rect, 0, 4)
    assert image.get_bounding_rect().bottom <= rect.bottom * 4
    assert image.get_bounding_rect(min_alpha=200).height >= 50
    assert image.get_at((0, 0)).a == 0
    image.fill((0, 0, 0, 0))
    art.draw_defeat(image, rect, 0, 4, False)
    assert not image.get_bounding_rect().width
    pygame.quit()


@pytest.mark.parametrize('glyph', LooseLetter.GLYPHS)
def test_letter_death_is_visual_only_and_expires_on_update(glyph):
    game = Game()
    level = LevelScene(game, 'notepad')
    enemy = next(e for e in level.enemies if isinstance(e, LooseLetter))
    enemy.glyph = glyph
    rect = enemy.rect.copy()
    enemy.take_hit(1)
    assert not enemy.alive
    level._on_enemy_killed(enemy)
    level.enemies.remove(enemy)
    assert level.letter_defeats == [(rect, LooseLetter.DEFEAT_TIME, enemy.glyph)]
    assert level.draw_presentation(game.presentation)
    level.update(LooseLetter.DEFEAT_TIME + .01)
    assert not level.letter_defeats
    assert enemy not in level.enemies
    level._load()
    assert not level.letter_defeats
    pygame.quit()


def test_notepad_distributes_variants_and_keeps_them_after_reload():
    game = Game()
    level = LevelScene(game, 'notepad')
    before = [(e.glyph, e.rect.copy()) for e in level.enemies if isinstance(e, LooseLetter)]
    assert len(before) == 7
    assert [glyph for glyph, _ in before] == [LooseLetter.GLYPHS[i%len(LooseLetter.GLYPHS)] for i in range(len(before))]
    level._load()
    assert before == [(e.glyph, e.rect) for e in level.enemies if isinstance(e, LooseLetter)]
    assert all(e.rect.size == (10, 12) and e.hp == 1 for e in level.enemies if isinstance(e, LooseLetter))
    pygame.quit()
