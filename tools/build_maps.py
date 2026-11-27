"""Regenera mapas desde los generadores de cada nivel; sobrescribe los TMX."""
from pathlib import Path
import os
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from general.core.resources import map_path, resource_path
from general.world.map_builder import DESERT, DIRT, GLITCH, GRASS, HAZARD, LAYERS, MapBuilder, PLANK, ROWS, STONE, STRUCK, T, TEXT, TILECOUNT, test_map
from niveles._01_pradera.mapas.generador import level1
from niveles._02_castillo.mapas.generador import level2
from niveles._06_bloc.mapas.generador import notepad
from niveles._07_chrome.mapas.generador import offline
from niveles._08_word.mapas.generador import word
from niveles._09_excel.mapas.generador import excel
from niveles._10_papelera.mapas.generador import recycle
from niveles._11_spotify.mapas.generador import spotify

MAPS_DIR = resource_path('maps')

MAPS = {
    "spotify": spotify,
    "recycle": recycle,
    "excel": excel,
    "word": word,
    "test": test_map,
    "level1": level1,
    "level2": level2,
    "notepad": notepad,
    "offline": offline,
}


def main() -> None:
    for name, build in MAPS.items():
        target = map_path(f'{name}.tmx')
        target.parent.mkdir(parents=True, exist_ok=True)
        tiles = os.path.relpath(resource_path('tiles/placeholder.png'), target.parent).replace('\\', '/')
        content = build().tmx().replace('../tiles/placeholder.png', tiles)
        target.write_text(content, encoding='utf-8')
    print(f"{len(MAPS)} mapas generados en {MAPS_DIR}")


if __name__ == "__main__":
    main()
