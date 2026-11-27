"""Localiza recursos por su identificador, independientemente de su nivel propietario."""
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SHARED_ROOT = PROJECT_ROOT / 'general' / 'recursos'
CATALOG_PATH = PROJECT_ROOT / 'niveles/recursos.json'
CATALOG = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))


def resource_path(relative: str | Path, root: Path | None = None) -> Path:
    """Conserva raíces personalizadas para pruebas y generación en carpetas temporales."""
    root = Path(root) if root is not None else SHARED_ROOT
    key = Path(relative).as_posix()
    if root.resolve() == SHARED_ROOT.resolve() and key in CATALOG:
        return PROJECT_ROOT / CATALOG[key]
    return root / relative


def map_path(filename: str | Path) -> Path:
    return resource_path(Path('maps') / filename)


def resource_file(directory: Path, filename: str | Path) -> Path:
    """Resuelve archivos de un subdirectorio de recursos; respeta carpetas externas."""
    candidate = Path(directory) / filename
    try:
        relative = candidate.resolve().relative_to(SHARED_ROOT.resolve())
    except ValueError:
        return candidate
    return resource_path(relative)
