"""Pygame sin ventana ni audio reales, y partidas guardadas en una carpeta temporal."""

import os
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["NULL_SAVE_DIR"] = tempfile.mkdtemp(prefix="null_save_")

import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_save():
    """Cada prueba empieza sin partida guardada (todas comparten la carpeta temporal)."""
    from general.core import save

    save.save_path().unlink(missing_ok=True)
    yield
