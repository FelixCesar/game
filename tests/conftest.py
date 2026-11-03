"""Pygame sin ventana ni audio reales, y partidas guardadas en una carpeta temporal."""

import os
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["NULL_SAVE_DIR"] = tempfile.mkdtemp(prefix="null_save_")
