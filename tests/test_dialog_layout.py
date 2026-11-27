from general.core.resources import resource_path
import json

import pygame

import settings as s
from general.core.game import Game
from general.scenes.dialog_scene import DialogScene, MARGIN


def confirm(game, scene):
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
    scene.update(0)
    game.input.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)])


def test_long_dialog_paginates_without_losing_text_or_changing_source():
    game = Game()
    text = '¡Pix! ¿Dónde está la salida? ' * 24
    lines = [text, 'Fin.']
    scene = DialogScene(game, lines)
    assert len(scene.pages[0]) > 1 and scene.lines == lines
    assert ''.join(''.join(page.split()) for page in scene.pages[0]) == ''.join(text.split())
    for page in scene.pages[0]:
        assert len(page.split('\n')) <= 2
        assert all(scene.font.size(row)[0] <= s.ANCHO_INTERNO - 2 * MARGIN - 12 for row in page.split('\n'))
    pygame.quit()


def test_confirm_reveals_then_changes_page_and_closes_once():
    game = Game()
    closed = []
    scene = DialogScene(game, ['Una frase con varias palabras. ' * 30], lambda: closed.append(True))
    game.scenes.push(scene)
    confirm(game, scene)
    assert scene.index == 0 and scene.page == 0
    assert scene.shown == len(scene.pages[0][0])
    confirm(game, scene)
    assert scene.page == 1 and scene.shown == 0
    for _ in range(2 * len(scene.pages[0])):
        confirm(game, scene)
    assert game.scenes.empty and closed == [True]
    pygame.quit()


def test_unbroken_word_newlines_and_empty_dialog_are_safe():
    game = Game()
    scene = DialogScene(game, ['á' * 300 + '\n\n¿Final?'])
    assert ''.join(''.join(page.split()) for page in scene.pages[0]) == 'á' * 300 + '¿Final?'
    assert all(scene.font.size(row)[0] <= 452 for page in scene.pages[0] for row in page.split('\n'))
    empty = DialogScene(game, [])
    game.scenes.push(empty)
    empty.draw(game.surface)
    confirm(game, empty)
    assert game.scenes.empty
    pygame.quit()


def test_all_scripted_dialogs_fit_and_spanish_glyphs_exist():
    game = Game()
    dialogs = json.loads((resource_path('dialog/dialogs.json', s.CARPETA_RECURSOS)).read_text(encoding='utf-8'))
    for lines in dialogs.values():
        scene = DialogScene(game, lines)
        for pages in scene.pages:
            for page in pages:
                for row in page.split('\n'):
                    assert scene.font.size(row)[0] <= 452
    assert all(metric is not None for metric in scene.font.metrics('áéíóúüñÁÉÍÓÚÜÑ¡¿←→↑↓'))
    pygame.quit()
