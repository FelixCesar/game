"""PixelFX exportado: tiempo, transparencia, capas y modo reducido."""
from pathlib import Path
from general.core.resources import resource_path
import hashlib
import json

import pygame
import pytest

from general.core.game import Game
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene, WINDOW_TIME


def test_exported_wipe_is_pinned_transparent_and_deterministic():
    from general.fx.pixelfx_wipe import PixelFXWipe

    game = Game()
    effect = PixelFXWipe(game.assets)
    manifest = json.loads((resource_path('art/efectos/pixelfx/UPSTREAM.json', game.assets.root)).read_text())
    assert manifest['commit'] == '5294518ce7c72e48b6100a744596e0acf57f2826'
    for name, digest in manifest['sha256'].items():
        assert hashlib.sha256((resource_path(Path('art/efectos/pixelfx') / name, game.assets.root)).read_bytes()).hexdigest() == digest
    assert len(effect.frames) == 55 and effect.fps == 30 and effect.duration == pytest.approx(1.8)
    source = game.assets.image(effect.SHEET)
    before = pygame.image.tobytes(source, 'RGBA')
    results = []
    for at in (-.1, 0, .4, .9, 1.4, 1.8, 2, .4):
        surface = pygame.Surface((640, 360), pygame.SRCALPHA)
        effect.draw(surface, at)
        results.append(pygame.image.tobytes(surface, 'RGBA'))
    assert not any(results[0]) and not any(results[1]) and not any(results[5]) and not any(results[6])
    assert results[2] == results[7] and results[2] != results[3] != results[4]
    assert pygame.image.tobytes(source, 'RGBA') == before
    assert len(effect.scaled) <= 2
    pygame.quit()


def test_effect_is_behind_hand_and_caption_and_restores_clip(monkeypatch):
    game = Game()
    scene = CrashScene(game, game.presentation)
    scene.step = 'window'
    scene.timer.start(WINDOW_TIME - 3.4)
    calls = []
    class Effect:
        def draw(self, surface, at):
            calls.append('efecto')
            assert at == pytest.approx(.1)
    scene.rupture_fx = Effect()
    monkeypatch.setattr(scene, '_pov_world', lambda *a: calls.append('mundo'))
    monkeypatch.setattr(scene, '_ledge_debris', lambda *a: None)
    monkeypatch.setattr(scene, '_free_hand', lambda *a: calls.append('mano'))
    monkeypatch.setattr(scene, '_caption', lambda *a, **k: calls.append('texto'))
    monkeypatch.setattr(scene, '_draw_skip_hint', lambda *a: None)
    clip = game.presentation.get_rect().inflate(-12, -12)
    game.presentation.set_clip(clip)
    scene.draw_presentation(game.presentation)
    assert calls == ['mundo', 'efecto', 'mano', 'texto']
    assert game.presentation.get_clip() == clip
    pygame.quit()


def test_reduced_effects_do_not_construct_the_animation(monkeypatch):
    from general.fx.pixelfx_wipe import PixelFXWipe

    game = Game()
    game.save['options']['reduce_effects'] = True
    monkeypatch.setattr(PixelFXWipe, '__init__', lambda *a: pytest.fail('Efecto animado en modo reducido'))
    scene = CrashScene(game, game.presentation)
    scene.step = 'window'
    scene.timer.start(.1)
    scene.draw_presentation(game.presentation)
    assert scene.rupture_fx is None
    pygame.quit()


def test_wipe_clock_continues_through_break_without_restarting():
    game = Game()
    scene = CrashScene(game, game.presentation)
    scene.step = 'window'
    scene.timer.start(.2)
    scene._break_screen()
    assert scene.fx_time == pytest.approx(.7)
    scene.update(.1)
    assert scene.fx_time == pytest.approx(.8)
    pygame.quit()


def test_pradera_does_not_create_or_play_the_crash_effect(monkeypatch):
    from general.fx.pixelfx_wipe import PixelFXWipe
    from general.scenes.level_scene import LevelScene

    game = Game()
    monkeypatch.setattr(PixelFXWipe, '__init__', lambda *a: pytest.fail('PixelFX fuera del colapso'))
    level = LevelScene(game, 'level1')
    game.scenes.push(level)
    game.input.update([])
    game.scenes.update(1 / 60)
    game.scenes.draw(game.surface, game.presentation)
    assert game.scenes.top is level
    pygame.quit()
