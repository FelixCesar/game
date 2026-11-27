"""Audita fuentes y muestra los 11 estados de ambos protagonistas.

Uso: .venv/Scripts/python tools/preview_personajes.py [--capture] [--pose 2]
"""

import argparse
import json
import sys
from pathlib import Path

import pygame

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from general.core.resources import resource_path
import settings as s
from general.core.assets import Assets
from general.core.save import CHARACTERS
from general.entities.character_art import CHARACTER_STATES, animation_frames, draw_character

CELL_W, CELL_H = 208, 168
COLUMNS = 6
SIZE = (CELL_W * COLUMNS, 4 * CELL_H + 64)


def audit_sources(assets: Assets) -> dict:
    """Comprueba alfa, cobertura opaca y todas las regiones mediante el cargador real."""
    report = {"sources": [], "states": 0, "poses": 0, "warnings": []}
    folder = resource_path(Path('art') / 'personajes', assets.root)
    for metadata in sorted(folder.glob("*_encuadres_v1.json")):
        stem = metadata.name.removesuffix("_encuadres_v1.json")
        data = json.loads(metadata.read_text("utf-8"))
        for character in CHARACTERS:
            entry = data[character]
            if isinstance(entry, list):
                frames = entry
            elif "frames" in entry:
                frames = entry["frames"]
            else:
                frames = [frame for state in entry.values() for frame in state["frames"]]
            path = folder / f"{character}_{stem}_fuente_v1.png"
            source = pygame.image.load(path)
            if source.get_size() != (2172, 724) or not source.get_flags() & pygame.SRCALPHA:
                raise ValueError(f"Tamaño o canal alfa incompatible: {path.name}")
            corners = ((0, 0), (2171, 0), (0, 723), (2171, 723))
            corner_alpha = max(source.get_at(point).a for point in corners)
            if corner_alpha > 1:
                raise ValueError(f"Fondo opaco en esquinas: {path.name}")
            if corner_alpha:
                report["warnings"].append(f"{path.name}: alfa residual 1/255 en esquina exterior")
            opaque = pygame.mask.from_surface(source, 199)
            covered = pygame.Mask(source.get_size())
            for frame in frames:
                box = pygame.Rect(frame["box"])
                region = pygame.mask.from_surface(source.subsurface(box), 199)
                covered.draw(region, box.topleft)
                if frame["pivot"][1] != box.bottom:
                    raise ValueError(f"Base incompatible: {path.name}")
            lost = opaque.count() - covered.overlap_area(opaque, (0, 0))
            if lost:
                raise ValueError(f"{path.name}: se recortan {lost} píxeles opacos")
            report["sources"].append({"file": path.name, "frames": len(frames),
                                      "lost_opaque_pixels": lost})
    for character in CHARACTERS:
        for state in CHARACTER_STATES:
            frames, _ = animation_frames(assets, character, state)
            distinct = {pygame.image.tobytes(image, "RGBA") for image, _ in frames}
            if len(distinct) != len(frames):
                raise ValueError(f"Poses repetidas: {character}/{state}")
            report["states"] += 1
            report["poses"] += len(frames)
    return report


def draw_gallery(surface: pygame.Surface, animations: dict, pose: int) -> None:
    surface.fill("#202433")
    font = pygame.font.Font(None, 21)
    surface.blit(font.render("NULL | Hojas completas: hombre y mujer", False, "#FFF1C1"), (16, 10))
    hint = "Espacio: pausa | Flechas: pose | Esc: salir | Galería de poses, no simulación física"
    surface.blit(font.render(hint, False, "#BCC9D4"), (16, 35))
    for index, ((character, state), (frames, reference)) in enumerate(animations.items()):
        left, top = (index % COLUMNS) * CELL_W, 64 + (index // COLUMNS) * CELL_H
        cell = pygame.Rect(left + 4, top + 4, CELL_W - 8, CELL_H - 8)
        surface.fill("#334654", cell)
        current = pose % len(frames)
        image, pivot = frames[current]
        body = draw_character(surface, (image, pivot, reference),
                              (left + CELL_W / 2, top + 137), 96)
        if not cell.contains(body):
            raise ValueError(f"La galería recorta {character}/{state}")
        pygame.draw.line(surface, "#90B064", (left + 12, top + 137),
                         (left + CELL_W - 12, top + 137))
        title = f"{character} / {state}  {current + 1}/{len(frames)}"
        surface.blit(font.render(title, False, "#FFF1C1"), (left + 10, top + 145))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--pose", type=int, default=0)
    args = parser.parse_args()
    pygame.init()
    try:
        window = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("NULL — Auditoría de personajes")
        assets = Assets()
        report = audit_sources(assets)
        output = s.CARPETA_BASE / "tasks" / "evidence"
        output.mkdir(parents=True, exist_ok=True)
        (output / "auditoria_personajes.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        animations = {(character, state): animation_frames(assets, character, state)
                      for character in CHARACTERS for state in CHARACTER_STATES}
        clock = pygame.time.Clock()
        elapsed, pose, paused, running = 0.0, args.pose, False, True
        while running:
            dt = clock.tick(30) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        paused = not paused
                    elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                        paused = True
                        pose += 1 if event.key == pygame.K_RIGHT else -1
            if not paused and not args.capture:
                elapsed += dt
                pose = args.pose + int(elapsed * 4)
            draw_gallery(window, animations, pose)
            pygame.display.flip()
            if args.capture:
                path = output / f"personajes_pose_{args.pose}.png"
                pygame.image.save(window, path)
                print(f"Auditoría: {len(report['sources'])} hojas, {report['poses']} poses. {path}")
                running = False
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
