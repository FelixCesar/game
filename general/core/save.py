"""Guardado del progreso en JSON en la carpeta de datos del usuario."""

import copy
import json
import logging
import os
from pathlib import Path

import settings as s

log = logging.getLogger(__name__)
CHARACTERS = ("hombre", "mujer")

DEFAULTS: dict = {
    "level": "level1",
    "character": "hombre",
    "started": False,
    "glitches": [],
    "fragments": [],  # ids "nivel:id"
    "dev_notes": [],
    "endings": [],
    "flags": [],  # hitos de la historia: "desktop_intro", "notepad_done"...
    "options": {
        "music_volume": s.VOLUMEN_MUSICA,
        "sfx_volume": s.VOLUMEN_EFECTOS,
        "scale": s.ESCALA_INICIAL,
        "reduce_effects": s.REDUCIR_EFECTOS,
        "fourth_wall": s.CUARTA_PARED,
        "desktop_capture": s.CAPTURAR_CUARTA_PARED,
    },
}


def save_path() -> Path:
    """`NULL_SAVE_DIR` permite usar otra carpeta (las pruebas lo usan)."""
    if "NULL_SAVE_DIR" in os.environ:
        return Path(os.environ["NULL_SAVE_DIR"]) / "save.json"
    return Path(os.environ.get("APPDATA") or Path.home()) / "NULL" / "save.json"


def load(path: Path | None = None) -> dict:
    """Recupera campos válidos y completa los inválidos sin modificar el archivo."""
    path = path or save_path()
    data = copy.deepcopy(DEFAULTS)
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return data
    except (OSError, ValueError):
        log.warning("Partida guardada ilegible en %s; se usan valores nuevos", path)
        return data
    if isinstance(stored, dict):
        data.update({k: v for k, v in stored.items() if k in DEFAULTS})
        if "started" not in stored and stored.get("level") in (*s.NIVELES, "desktop"):
            data["started"] = True
    if data["character"] not in CHARACTERS:
        data["character"] = DEFAULTS["character"]
    if data['level'] not in (*s.NIVELES, 'desktop'):
        data['level'] = DEFAULTS['level']
    data["started"] = data["started"] is True
    for key in ('glitches', 'fragments', 'flags'):
        value = data[key]
        data[key] = [item for item in value if isinstance(item, str)] if isinstance(value, list) else []
    for key in ('dev_notes', 'endings'):
        if not isinstance(data[key], list):
            data[key] = []
    options = copy.deepcopy(DEFAULTS['options'])
    if isinstance(data['options'], dict):
        options.update(data['options'])
    for key in ('reduce_effects', 'fourth_wall', 'desktop_capture'):
        if type(options[key]) is not bool:
            options[key] = DEFAULTS['options'][key]
    for key in ('music_volume', 'sfx_volume'):
        value = options[key]
        if type(value) not in (int, float) or not 0 <= value <= 1:
            options[key] = DEFAULTS['options'][key]
    if type(options['scale']) is not int or options['scale'] <= 0:
        options['scale'] = DEFAULTS['options']['scale']
    data['options'] = options
    return data


def write(data: dict, path: Path | None = None) -> bool:
    """Escribe en un archivo temporal y lo reemplaza, para no dejar el guardado a medias."""
    path = path or save_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
        return True
    except (OSError, TypeError, ValueError):
        log.exception("No se pudo guardar la partida en %s", path)
        return False
