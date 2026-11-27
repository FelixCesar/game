"""Prueba P07 en Pygame con los píxeles originales, sin modificar el juego.

Uso: .venv/Scripts/python tools/preview_caminar.py [--capture]
"""

import argparse
import json
import sys
from pathlib import Path

import pygame

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from general.core.resources import resource_path
import settings as s
from general.entities.entity import Animator


ROOT = resource_path(Path('art') / 'personajes', s.CARPETA_RECURSOS)
CELL = 448  # Encuadre de producción: contiene el original más alto (403 px) sin reducirlo.
PREVIEW_SIZE = (1000, 640)
GROUND_Y = 560
FOTOGRAMAS_SEGUNDO = 10


def load_walk(name: str) -> tuple[Animator, pygame.Surface, list[dict]]:
    """Alinea las seis poses en memoria y conserva íntegros los PNG fuente."""
    frames = json.loads((ROOT / "caminar_encuadres_v1.json").read_text("utf-8"))[name]
    source = pygame.image.load(ROOT / f"{name}_caminar_fuente_v1.png")
    if source.get_size() != (2172, 724) or len(frames) != 6:
        raise ValueError(f"Fuente de caminar inesperada: {name}")
    strip = pygame.Surface((CELL * len(frames), CELL), pygame.SRCALPHA)
    for i, data in enumerate(frames):
        x, y, width, height = data["box"]
        pivot_x, base = data["pivot"]
        box = pygame.Rect(x, y, width, height)
        target = pygame.Rect(CELL // 2 + x - pivot_x, CELL + y - base, width, height)
        if not source.get_rect().contains(box) or not pygame.Rect(0, 0, CELL, CELL).contains(target):
            raise ValueError(f"Encuadre fuera de límites: {name}, pose {i + 1}")
        # Sobre una celda vacía, ADD conserva también RGB y alfa originales sin recomposición.
        strip.blit(source, (i * CELL + target.x, target.y), box, pygame.BLEND_RGBA_ADD)
    return Animator(strip, FOTOGRAMAS_SEGUNDO), source, frames


def main() -> None:
    """Muestra ciclos a tamaño original; espacio pausa y flechas cambian de pose."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true", help="Guarda una captura y termina")
    args = parser.parse_args()
    pygame.display.init()
    pygame.font.init()
    try:
        window = pygame.display.set_mode(PREVIEW_SIZE)
        pygame.display.set_caption("NULL — Caminar con detalle original")
        clock = pygame.time.Clock()
        font = pygame.font.Font(None, 26)
        title = pygame.font.Font(None, 34)
        animations = [load_walk(name)[0] for name in ("hombre", "mujer")]
        elapsed = 0.0
        paused = False
        running = True
        while running:
            dt = clock.tick(60) / 1000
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
                        step = 1 if event.key == pygame.K_RIGHT else -1
                        elapsed = ((int(elapsed * FOTOGRAMAS_SEGUNDO + 1e-6) + step) % 6) / FOTOGRAMAS_SEGUNDO
            if not paused and not args.capture:
                elapsed += dt
            window.fill(s.COLOR_CONTORNO)
            window.blit(title.render("NULL — Detalle original", False, "#FFF1C1"), (24, 24))
            for animation, label, left in zip(animations, ("Hombre", "Mujer"), (20, 520), strict=True):
                window.blit(font.render(label, False, "#FFF1C1"), (left + 20, 82))
                pygame.draw.rect(window, "#3C5669", (left, GROUND_Y - CELL, CELL, CELL))
                animation.time = elapsed
                window.blit(animation.frame, (left, GROUND_Y - CELL))
                pygame.draw.line(window, "#A6D85C", (left, GROUND_Y), (left + CELL - 1, GROUND_Y))
            pose = int(elapsed * FOTOGRAMAS_SEGUNDO) % 6 + 1
            status = f"Pose {pose}/6 | Espacio: pausa | Flechas: pose | Esc: salir"
            window.blit(font.render(status, False, "#FFF1C1"), (24, 592))
            pygame.display.flip()
            if args.capture:
                output = s.CARPETA_BASE / "tasks" / "evidence" / "p07_pygame_original.png"
                output.parent.mkdir(parents=True, exist_ok=True)
                pygame.image.save(window, output)
                print(f"Captura del render Pygame: {output}")
                running = False
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
