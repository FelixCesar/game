import pygame
import pytest

from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.arte.notepad_art import NotepadArt


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
def test_notepad_native_character_and_editor_preserve_geometry(character):
    game = Game()
    game.save['character'] = character
    level = LevelScene(game, 'notepad')
    before = {name: tuple(tuple(row) for row in cells) for name, cells in level.tilemap.layers.items()}
    rect = level.player.rect.copy()
    hp = level.player.hp
    assert level.draw_presentation(game.presentation)
    assert isinstance(level.notepad_art, NotepadArt)
    assert level.player.rect == rect and level.player.hp == hp
    assert all(tuple(tuple(row) for row in cells) == before[name] for name, cells in level.tilemap.layers.items())
    frames, _ = level.notepad_art.animations['idle']
    assert frames[0][0].get_parent() is game.assets.image(f'art/personajes/{character}_reposo_fuente_v1.png')
    assert level.notepad_art.text.size('iiii')[0] == level.notepad_art.text.size('WWWW')[0]
    pygame.quit()


def test_text_platform_has_exact_top_edge_and_stays_inside_tile_run():
    game = Game()
    art = NotepadArt(game.assets, 'hombre')
    image = pygame.Surface((240, 80), pygame.SRCALPHA)
    rect = pygame.Rect(20, 20, 176, 16)
    art.draw_platform(image, rect, 72)
    assert rect.contains(image.get_bounding_rect())
    assert all(image.get_at((x, rect.top))[:3] == (37, 54, 75) for x in range(rect.left, rect.right))
    assert len({tuple(color) for color in pygame.surfarray.array3d(image.subsurface(rect)).reshape(-1, 3)}) > 2
    pygame.quit()


def test_missing_character_source_keeps_notepad_playable_with_basic_renderer(tmp_path):
    game = Game()
    level = LevelScene(game, 'notepad')
    game.assets.root = tmp_path
    assert level.draw_presentation(game.presentation) is False
    level.draw(game.surface)
    pygame.quit()

@pytest.mark.parametrize('progress', (0, 3, 7))
def test_word_status_tracks_real_puzzle_and_keeps_render_read_only(progress):
    game = Game()
    level = LevelScene(game, 'notepad')
    assert level.draw_presentation(game.presentation)
    art = level.notepad_art
    level.next_letter = progress
    level.word_done = progress == len(level.letter_keys)
    for key in level.letter_keys:
        key.lit = key.order < progress
    before = [(key.lit, key.rect.copy()) for key in level.letter_keys]
    image = pygame.Surface((480, 270), pygame.SRCALPHA)
    art.draw_status(image, level)
    assert image.get_bounding_rect().top == 256
    assert image.get_bounding_rect().bottom == 270
    for i in range(7):
        expected = art.WORD_DONE if i < progress else art.WORD_NEXT if i == progress else art.WORD_PENDING
        assert image.get_at((art.WORD_X + i * art.WORD_CELL, 257))[:3] == pygame.Color(expected)[:3]
    assert before == [(key.lit, key.rect) for key in level.letter_keys]
    assert level.next_letter == progress
    pygame.quit()

def test_puzzle_key_uses_editor_palette_without_changing_hitbox():
    game = Game()
    level = LevelScene(game, 'notepad')
    level.draw_presentation(game.presentation)
    key = level.letter_keys[0]
    rect = key.rect.copy()
    image = pygame.Surface((480, 270), pygame.SRCALPHA)
    level.notepad_art.draw_key(image, key, (0, key.rect.y - 40), 0)
    assert image.get_bounding_rect() == rect.move(0, 40 - rect.y)
    assert key.rect == rect and not key.lit
    pygame.quit()


def test_document_and_platforms_share_poem_instead_of_commands():
    assert len(NotepadArt.POEM)==10
    assert NotepadArt.POEM==tuple(line for _,_,lines in NotepadArt.CHAPTERS for line in lines)
    text=' '.join(title+' '+' '.join(lines) for _,title,lines in NotepadArt.CHAPTERS).lower()
    assert not any(command in text for command in ('saltar','salto','guardar','golpea','sube','clip:'))
