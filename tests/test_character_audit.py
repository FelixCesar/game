"""Auditoría de hojas completas y rechazo de bases que no usa el renderer."""
from general.core.resources import resource_path

import json

import pygame
import pytest

from general.core.assets import Assets
from general.entities.character_art import animation_frames
from tools.preview_personajes import audit_sources


def test_all_character_sources_pass_audit():
    pygame.init()
    pygame.display.set_mode((1, 1))
    report = audit_sources(Assets())
    assert len(report["sources"]) == 20
    assert report["states"] == 22 and report["poses"] == 80
    assert all(source["lost_opaque_pixels"] == 0 for source in report["sources"])
    pygame.quit()


@pytest.mark.parametrize("character", ("hombre", "mujer"))
def test_loader_rejects_vertical_pivot_that_does_not_match_frame_base(tmp_path, character):
    assets = Assets()
    assets.image(f"art/personajes/{character}_reposo_fuente_v1.png")
    data = json.loads((resource_path('art/personajes/reposo_encuadres_v1.json', assets.root)).read_text("utf-8"))
    data[character]["frames"][0]["pivot"][1] -= 10
    folder = tmp_path / "art/personajes"
    folder.mkdir(parents=True)
    (folder / "reposo_encuadres_v1.json").write_text(json.dumps(data), encoding="utf-8")
    assets.root = tmp_path
    with pytest.raises(ValueError, match="base"):
        animation_frames(assets, character, "idle")
