"""Cambiar un ajuste debe afectar al comportamiento o avisar del error concreto."""
import importlib
import math

import pytest

import settings as s
from general.core.configuration import apply_player_tuning, validate_settings
from general.entities.player import Player
from test_player_physics import FakeInput, FLAT, FLOOR_TOP, make_map, step


def test_current_settings_are_valid():
    assert validate_settings() == []


@pytest.mark.parametrize('name,value', [('FOTOGRAMAS_SEGUNDO', 0), ('VIDA_MAXIMA', 0),
                                    ('VELOCIDAD_CAMINAR', -1), ('GRAVEDAD', math.nan),
                                    ('FOTOGRAMAS_ANIMACION', 0), ('TOLERANCIA_SALTO_BORDE', -1),
                                    ('DANO_ESPADA', -1), ('DANO_ENEMIGOS', -1)])
def test_invalid_root_setting_names_the_file_and_variable(monkeypatch, name, value):
    monkeypatch.setattr(s, name, value)
    assert any('settings.py' in error and name in error for error in validate_settings())


def test_invalid_level_setting_names_the_level(monkeypatch):
    from niveles._08_word import config
    monkeypatch.setattr(config, 'AUTOCORRECTOR_VIDA', 0)
    assert any('niveles/_08_word/config.py' in error and 'AUTOCORRECTOR_VIDA' in error
               for error in validate_settings())


@pytest.mark.parametrize('auto', [False, True])
def test_global_and_level_speed_multiply_real_movement(monkeypatch, auto):
    from niveles._01_pradera import config
    monkeypatch.setattr(s, 'MULTIPLICADOR_VELOCIDAD_JUGADOR', 0.5)
    monkeypatch.setattr(config, 'MULTIPLICADOR_VELOCIDAD_JUGADOR', 0.5)
    player = Player((48, FLOOR_TOP - s.CAJA_COLISION_JUGADOR[1]))
    apply_player_tuning(player, 'level1')
    player.auto_run_speed = 120 if auto else None
    controls = FakeInput(); controls.down.add('right')
    step(player, controls, make_map(FLAT), 10)
    assert player.vel.x == pytest.approx(30 if auto else s.VELOCIDAD_CAMINAR * 0.25)


def test_level_jump_multiplier_changes_the_impulse(monkeypatch):
    from niveles._01_pradera import config
    monkeypatch.setattr(config, 'MULTIPLICADOR_SALTO_JUGADOR', 0.5)
    player = Player((48, FLOOR_TOP - s.CAJA_COLISION_JUGADOR[1]))
    apply_player_tuning(player, 'level1')
    controls = FakeInput(); tilemap = make_map(FLAT)
    step(player, controls, tilemap, 5)
    controls.press('jump'); step(player, controls, tilemap)
    assert player.jumped_this_frame
    assert player.vel.y == pytest.approx(s.FUERZA_SALTO * 0.5 + s.GRAVEDAD / 60)


def test_word_platform_speed_control_reaches_the_movement_helper(monkeypatch):
    from niveles._08_word import config
    from niveles._08_word import escena
    from types import SimpleNamespace
    monkeypatch.setattr(config, 'MULTIPLICADOR_VELOCIDAD_PLATAFORMAS', 2)
    received = []
    monkeypatch.setattr(escena, 'move_pages', lambda pages, player, dt: received.append(dt))
    escena.WordScene._move_pages(SimpleNamespace(pages=[], player=None), 0.1)
    assert received == [0.2]


def test_real_level_receives_its_player_overrides(monkeypatch):
    from niveles._01_pradera import config
    from general.core.game import Game
    from general.scenes.levels import open_level
    monkeypatch.setattr(config, 'MULTIPLICADOR_VELOCIDAD_JUGADOR', 0.5)
    level = open_level(Game(), 'level1')
    assert level.player.speed_multiplier == 0.5


def test_chaser_multiplier_affects_the_speed_stored_in_the_map(monkeypatch):
    from niveles._06_bloc import config
    from general.core.game import Game
    from general.scenes.levels import open_level
    monkeypatch.setattr(config, 'MULTIPLICADOR_VELOCIDAD_PERSEGUIDORES', 2)
    level = open_level(Game(), 'notepad')
    assert level.chasers[0].speed == 60


def test_antenna_uses_its_level_dimensions_and_hits(monkeypatch):
    from niveles._07_chrome import config
    from general.entities.interactables import Antenna
    monkeypatch.setattr(config, 'ANTENA_TAMANO', (16, 32))
    monkeypatch.setattr(config, 'ANTENA_GOLPES', 5)
    antenna = Antenna(0, 0, 0)
    assert antenna.rect.size == (16, 32)
    antenna.hits = 4
    assert not antenna.active
    antenna.hits = 5
    assert antenna.active


def test_cutscene_signals_cannot_outlive_the_cutscene(monkeypatch):
    from niveles._08_word import config
    monkeypatch.setattr(config, 'WORD_ENTRADA_ESCENA_ENTRADA_DURACION', 1)
    assert any('WORD_ENTRADA_ESCENA_ENTRADA_SENALES' in error and 'posterior' in error
               for error in validate_settings())


def test_zero_tempo_and_wrong_health_type_report_errors(monkeypatch):
    from niveles._11_spotify import config
    monkeypatch.setattr(config, 'SPOTIFY_ESCENA_PULSO', 0)
    monkeypatch.setattr(s, 'GUARDIAN_VIDA', 'muchos')
    errors = validate_settings()
    assert any('SPOTIFY_ESCENA_PULSO' in error for error in errors)
    assert any('GUARDIAN_VIDA' in error for error in errors)


def test_usage_audit_follows_aliases_without_calling_them_dead(tmp_path):
    from tools.audit_settings import usage_report
    (tmp_path / 'settings.py').write_text('BASE = 1\nACTIVE = BASE\nUNUSED = 2\n')
    folder = tmp_path / 'general'; folder.mkdir()
    (folder / 'example.py').write_text('import settings as s\nvalue = s.ACTIVE\n')
    result = usage_report(tmp_path)
    assert [item['name'] for item in result['unused']] == ['UNUSED']


def test_shatter_accepts_a_level_grid():
    import pygame
    from general.fx.transitions import Shatter
    effect = Shatter(pygame.Surface((80, 48)), grid=(2, 3))
    assert len(effect.pieces) == 6


def test_game_rejects_invalid_settings_before_starting(monkeypatch):
    from general.core.game import Game
    monkeypatch.setattr(s, 'FOTOGRAMAS_SEGUNDO', 0)
    with pytest.raises(ValueError, match=r'settings.py: FOTOGRAMAS_SEGUNDO'):
        Game()


def test_cutscene_signals_must_stay_in_order(monkeypatch):
    from niveles._08_word import config
    monkeypatch.setattr(config, 'WORD_ENTRADA_ESCENA_ENTRADA_SENALES', ((2, 'jump.wav'), (1, 'land.wav')))
    assert any('WORD_ENTRADA_ESCENA_ENTRADA_SENALES' in error and 'orden' in error
               for error in validate_settings())


def test_platform_can_be_stopped_but_not_given_an_invalid_speed(monkeypatch):
    from niveles._08_word import config
    monkeypatch.setattr(config, 'MULTIPLICADOR_VELOCIDAD_PLATAFORMAS', 0)
    assert validate_settings() == []
    monkeypatch.setattr(config, 'MULTIPLICADOR_VELOCIDAD_PLATAFORMAS', -1)
    assert any('MULTIPLICADOR_VELOCIDAD_PLATAFORMAS' in error for error in validate_settings())


def test_dj_damage_setting_controls_the_attack_zones(monkeypatch):
    import pygame
    from types import SimpleNamespace
    from niveles._11_spotify import config
    from niveles._11_spotify.escena import SpotifyScene
    from general.scenes.level_scene import LevelScene
    monkeypatch.setattr(config, 'DJ_ALEATORIO_DANO', 3)
    monkeypatch.setattr(LevelScene, '_hazards', lambda self: None)
    scene = SpotifyScene.__new__(SpotifyScene)
    scene.time = 0
    scene.equalizers = []
    scene.player = SimpleNamespace(rect=pygame.Rect(0, 0, 10, 10))
    scene.bosses = [SimpleNamespace(active=True, state='attack', zones=lambda: [scene.player.rect])]
    damage = []
    scene._hurt = lambda amount, x: damage.append(amount)
    scene._hazards()
    assert damage == [3]


def test_zero_damage_does_not_interrupt_the_player():
    from general.scenes.level_scene import LevelScene
    # Sin inicializar: cualquier acceso al jugador o al juego revelaría que no salió a tiempo.
    LevelScene._hurt(LevelScene.__new__(LevelScene), 0, 0)
