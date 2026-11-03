"""Comprueba que los placeholders tienen los tamaños de ARTE_Y_AUDIO.md."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from gen_placeholders import PIX_ANIMATIONS, build  # noqa: E402


def test_placeholder_sizes() -> None:
    images = build()
    assert images["sprites/pix_run.png"].get_size() == (16 * PIX_ANIMATIONS["run"], 16)
    assert images["sprites/dino.png"].get_size() == (48, 52)
    assert images["tiles/placeholder.png"].get_size() == (80, 16)
    assert images["sprites/missing_guard.png"].get_size() == (16, 16)
