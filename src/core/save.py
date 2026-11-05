"""Guardado del progreso en JSON en la carpeta de datos del usuario."""

import copy
import json
import logging
import os
from pathlib import Path

import settings as s

log = logging.getLogger(__name__)

DEFAULTS: dict = {
    "level": "level1",
    "glitches": [],
    "fragments": [],  # ids "nivel:id"
    "dev_notes": [],
    "endings": [],
    "flags": [],  # hitos de la historia: "desktop_intro", "notepad_done"...
    "options": {
        "music_volume": 0.7,
        "sfx_volume": 0.8,
        "scale": 3,
        "reduce_effects": s.REDUCE_EFFECTS,
        "fourth_wall": s.FOURTH_WALL,
        "desktop_capture": s.FOURTH_WALL_CAPTURE,
    },
}


def save_path() -> Path:
    """`NULL_SAVE_DIR` permite usar otra carpeta (las pruebas lo usan)."""
    if "NULL_SAVE_DIR" in os.environ:
        return Path(os.environ["NULL_SAVE_DIR"]) / "save.json"
    return Path(os.environ.get("APPDATA") or Path.home()) / "NULL" / "save.json"


def load(path: Path | None = None) -> dict:
    """Si no existe o está dañado, empieza con los valores por defecto."""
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
    return data


def write(data: dict, path: Path | None = None) -> None:
    """Escribe en un archivo temporal y lo reemplaza, para no dejar el guardado a medias."""
    path = path or save_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
    except OSError:
        log.exception("No se pudo guardar la partida en %s", path)
