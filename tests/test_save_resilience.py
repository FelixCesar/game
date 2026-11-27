import json
from pathlib import Path

import pytest

from general.core import save
from general.core.game import Game


@pytest.mark.parametrize('options', [None, [], 'incorrecto', False])
def test_invalid_options_do_not_discard_progress_or_prevent_boot(options, tmp_path, monkeypatch):
    monkeypatch.setenv('NULL_SAVE_DIR', str(tmp_path))
    path = save.save_path()
    path.write_text(json.dumps(dict(level='excel', character='mujer', flags=['word_done'],
                                    fragments=['word:f1'], options=options)), encoding='utf-8')
    before = path.read_bytes()
    game = Game()
    assert game.option('reduce_effects') == save.DEFAULTS['options']['reduce_effects']
    assert game.save['level'] == 'excel' and game.save['character'] == 'mujer'
    assert game.save['flags'] == ['word_done'] and game.save['fragments'] == ['word:f1']
    assert game.save['started'] is True and path.read_bytes() == before


@pytest.mark.parametrize('value', [None, 'alto', -1, 2, float('nan'), True])
def test_invalid_volume_falls_back_without_losing_valid_preferences(value, tmp_path):
    path = tmp_path / 'save.json'
    path.write_text(json.dumps({'options': {'music_volume': value, 'sfx_volume': .2,
        'reduce_effects': True, 'custom_preference': 'retained'}}), encoding='utf-8')
    data = save.load(path)
    assert data['options']['music_volume'] == save.DEFAULTS['options']['music_volume']
    assert data['options']['sfx_volume'] == .2
    assert data['options']['reduce_effects'] is True
    assert data['options']['custom_preference'] == 'retained'
    assert all(key in data['options'] for key in save.DEFAULTS['options'])


def test_invalid_fields_are_repaired_independently_without_rewriting_source(tmp_path):
    path = tmp_path / 'save.json'
    path.write_text(json.dumps(dict(level=['excel'], character='mujer', flags=['word_done', None],
        fragments=['word:f1', 9], glitches=['clip', {}], dev_notes=None, endings='bad',
        options={'desktop_capture': 'false', 'scale': 0})), encoding='utf-8')
    before = path.read_bytes()
    data = save.load(path)
    assert data['level'] == 'level1' and data['character'] == 'mujer'
    assert data['flags'] == ['word_done'] and data['fragments'] == ['word:f1']
    assert data['glitches'] == ['clip'] and data['dev_notes'] == data['endings'] == []
    assert data['options']['desktop_capture'] is save.DEFAULTS['options']['desktop_capture']
    assert data['options']['scale'] == save.DEFAULTS['options']['scale']
    assert path.read_bytes() == before


def test_failed_replace_preserves_previous_valid_save(tmp_path, monkeypatch):
    path = tmp_path / 'save.json'
    assert save.write({'character': 'mujer', 'flags': ['word_done']}, path)
    before = path.read_bytes()
    def blocked(*args):
        raise OSError('blocked replace')
    monkeypatch.setattr(Path, 'replace', blocked)
    assert save.write({'character': 'hombre'}, path) is False
    assert path.read_bytes() == before


def test_uninterpreted_note_and_ending_lists_are_preserved(tmp_path):
    path = tmp_path / 'save.json'
    notes = ['dev:1', {'id': 2}]
    endings = [1, 'home']
    path.write_text(json.dumps(dict(dev_notes=notes, endings=endings)), encoding='utf-8')
    loaded = save.load(path)
    assert loaded['dev_notes'] == notes and loaded['endings'] == endings


def test_serialization_failure_and_invalid_json_leave_existing_bytes_intact(tmp_path):
    path = tmp_path / 'save.json'
    path.write_text('{incomplete', encoding='utf-8')
    before = path.read_bytes()
    assert save.load(path) == save.DEFAULTS and path.read_bytes() == before
    assert save.write({'invalid': object()}, path) is False
    assert path.read_bytes() == before
