"""Los ajustes de presentación deben estar conectados al juego, no ser ejemplos sueltos."""
import ast
import importlib
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
NIVELES = ('_01_pradera', '_02_castillo', '_03_mazmorra', '_04_bastidores', '_05_escritorio', '_06_bloc', '_07_chrome', '_08_word', '_09_excel', '_10_papelera', '_11_spotify', '_12_explorador', '_13_whatsapp', '_14_youtube', '_15_umbral', '_00_inicio', '_16_regreso')


@pytest.mark.parametrize('level', NIVELES)
def test_every_level_has_editable_config(level):
    module = importlib.import_module(f'niveles.{level}.config')
    assert any(key.isupper() and not key.startswith('_') for key in vars(module))
    text = Path(module.__file__).read_text(encoding='utf-8')
    lines = text.splitlines()
    for node in ast.parse(text).body:
        if isinstance(node, ast.Assign):
            assert lines[node.lineno - 2].lstrip().startswith('#'), ast.unparse(node.targets[0])


def test_boss_health_can_be_changed_in_its_level_config():
    script = '''
from niveles._08_word import config
config.AUTOCORRECTOR_VIDA = 11
from niveles._08_word.jefes.autocorrector import Autocorrector
boss = Autocorrector(0, 0, {})
assert boss.hp == boss.max_hp == 11
'''
    subprocess.run([sys.executable, '-c', script], cwd=ROOT, check=True)


def test_enemy_contact_damage_can_be_changed_in_its_level_config():
    script = '''
from niveles._01_pradera import config
config.BABA_DANO = 3
from niveles._01_pradera.enemigos.slime import Slime
enemy = Slime(0, 0, {})
assert enemy.damage == 3
'''
    subprocess.run([sys.executable, '-c', script], cwd=ROOT, check=True)


def test_player_speed_comes_from_root_settings(monkeypatch):
    import settings as s
    from general.entities.player import Player
    from general.world.tilemap import Tilemap
    from test_player_physics import FakeInput, step

    monkeypatch.setattr(s, 'VELOCIDAD_CAMINAR', 55)
    player = Player((32, 32))
    tilemap = Tilemap(100, 30, {})
    controls = FakeInput()
    controls.down.add('right')
    for _ in range(60):
        step(player, controls, tilemap)
    assert player.vel.x == pytest.approx(55)


def test_slime_speed_comes_from_meadow_config(monkeypatch):
    from niveles._01_pradera import config
    from niveles._01_pradera.enemigos.slime import Slime
    from test_player_physics import FLOOR_TOP, FLAT, make_map

    monkeypatch.setattr(config, 'BABA_VELOCIDAD', 10)
    enemy = Slime(48, FLOOR_TOP - Slime.SIZE[1], {})
    enemy.facing = 1
    start = enemy.pos.x
    enemy.update(0.1, None, make_map(FLAT))
    assert enemy.pos.x - start == pytest.approx(1)


@pytest.mark.parametrize('module_name,class_name,args', [
    ('niveles._12_explorador.jefes.indexador', 'Indexador', (0, 0, {})),
    ('niveles._13_whatsapp.jefes.conversation_group', 'ConversationGroup', ()),
    ('niveles._15_umbral.jefes.threshold_cursor', 'ThresholdCursor', ()),
    ('niveles._15_umbral.jefes.cursor_boss', 'CursorBoss', (0, 0)),
    ('niveles._13_whatsapp.jefes.family_group', 'FamilyGroup', (0, 0)),
])
def test_more_boss_health_keeps_three_valid_phases(monkeypatch, module_name, class_name, args):
    boss_type = getattr(importlib.import_module(module_name), class_name)
    monkeypatch.setattr(boss_type, 'HP', 18)
    boss = boss_type(*args)
    for health, phase in ((18, 1), (12, 2), (6, 3)):
        boss.hp = health
        assert boss.phase == phase
