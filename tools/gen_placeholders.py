"""Genera sprites placeholder en general/recursos/ para que el juego funcione sin arte final.

Uso: python tools/gen_placeholders.py
"""

import sys
from pathlib import Path

import pygame

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from general.core.resources import resource_path
import settings as s  # noqa: E402

T = s.TAMANO_BALDOSA
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Fotogramas por animación de Pix
PIX_ANIMATIONS = {
    "idle": 4,
    "run": 6,
    "jump": 2,
    "fall": 2,
    "dash": 3,
    "attack": 4,
    "hurt": 2,
    "death": 6,
    "glitch": 3,
}

ENEMIES = {
    "slime": (s.COLOR_HIERBA, "S"),
    "bat": ((0x5B, 0x3A, 0x7A), "B"),
    "torch": ((0xE0, 0x6F, 0x1F), "T"),
    "letter": (s.COLOR_TEXTO, "L"),
    "cactus": (s.COLOR_DINOSAURIO, "C"),
    "pterodactyl": (s.COLOR_DINOSAURIO, "P"),
    "npc_lorem": ((0xD9, 0xA0, 0x66), "?"),
    "sign": (s.COLOR_TIERRA, "T"),
}

DESKTOP_ICONS = {
    "notepad": (s.COLOR_WINDOWS_AZUL, "N"),
    "chrome": ((0xDB, 0x44, 0x37), "C"),
    "word": ((0x2B, 0x57, 0x9A), "W"),
    "excel": ((0x21, 0x73, 0x46), "X"),
    "recycle_bin": (s.COLOR_PIEDRA, "P"),
    "spotify": ((0x1D, 0xB9, 0x54), "S"),
    "whatsapp": ((0x25, 0xD3, 0x66), "W"),
}


def letter_square(size: tuple[int, int], color, letter: str, font: pygame.font.Font):
    """Cuadro de color con borde y una letra centrada."""
    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill(color)
    pygame.draw.rect(surf, s.COLOR_CONTORNO, surf.get_rect(), 1)
    text = font.render(letter, False, WHITE)
    surf.blit(text, text.get_rect(center=surf.get_rect().center))
    return surf


def missing_texture(size: tuple[int, int], cell: int = 4) -> pygame.Surface:
    """Rosa de textura faltante con cuadrícula negra."""
    surf = pygame.Surface(size)
    surf.fill(s.COLOR_MAZMORRA)
    for x in range(0, size[0], cell):
        for y in range(0, size[1], cell):
            if (x // cell + y // cell) % 2:
                surf.fill(BLACK, (x, y, cell, cell))
    return surf


def pix_strip(frames: int) -> pygame.Surface:
    """Tira horizontal de frames de 16x16: cuerpo azul 10x14, pluma amarilla y franja móvil."""
    strip = pygame.Surface((T * frames, T), pygame.SRCALPHA)
    w, h = s.CAJA_COLISION_JUGADOR
    for i in range(frames):
        body = pygame.Rect(i * T + (T - w) // 2, T - h, w, h)
        strip.fill(s.COLOR_PIX_ARMADURA, body)
        strip.fill(s.COLOR_PIX_CAPA, (body.x, body.y + 4 + i % (h - 5), w, 1))  # franja por frame
        strip.fill(s.COLOR_PIX_PENACHO, (body.centerx, body.y, 1, 1))
    return strip


def tileset() -> pygame.Surface:
    """Tileset en una fila: pasto, tierra, piedra, glitch_wall (rayado), hazard (rojo), plataforma,
    línea de texto, texto tachado (glitch) y suelo del desierto de Sin Conexión.

    El orden fija los gid de los mapas (1-9); ver tools/build_maps.py.
    """
    sheet = pygame.Surface((T * 9, T), pygame.SRCALPHA)
    for i, color in enumerate((s.COLOR_HIERBA, s.COLOR_TIERRA, s.COLOR_PIEDRA)):
        sheet.fill(color, (i * T, 0, T, T))
    glitch = pygame.Rect(3 * T, 0, T, T)
    sheet.fill(s.COLOR_FALLO_MAGENTA, glitch)
    sheet.set_clip(glitch)  # que las rayas no pisen el tile vecino
    for d in range(-T, T, 4):
        pygame.draw.line(sheet, s.COLOR_FALLO_CIAN, (glitch.x + d, T), (glitch.x + d + T, 0))
    sheet.set_clip(None)
    sheet.fill((0xC0, 0x20, 0x20), (4 * T, 0, T, T))
    for i in range(5):
        pygame.draw.rect(sheet, s.COLOR_CONTORNO, (i * T, 0, T, T), 1)
    # plataforma de un sentido: tabla fina de madera, para distinguirla de la piedra
    sheet.fill(s.COLOR_TIERRA, (5 * T, 0, T, 5))
    sheet.fill(s.COLOR_PIX_PENACHO, (5 * T, 0, T, 1))
    pygame.draw.rect(sheet, s.COLOR_CONTORNO, (5 * T, 0, T, 5), 1)
    # texto del Bloc de Notas: "palabras" negras sobre blanco; la versión tachada es el glitch
    for i in (6, 7):
        sheet.fill(s.COLOR_VENTANA, (i * T, 0, T, T))
        for x, w in ((1, 5), (8, 3), (12, 3)):
            sheet.fill(s.COLOR_TEXTO, (i * T + x, 5, w, 6))
    sheet.fill(s.COLOR_FALLO_MAGENTA, (7 * T, 7, T, 2))
    # suelo del desierto: línea gris con piedritas
    sheet.fill(s.COLOR_DINOSAURIO, (8 * T, 0, T, 2))
    sheet.fill(s.COLOR_DINOSAURIO, (8 * T + 4, 5, 2, 1))
    sheet.fill(s.COLOR_DINOSAURIO, (8 * T + 11, 8, 3, 1))
    return sheet


def guardian() -> pygame.Surface:
    """Guardián de Prueba 28x28: mitad caballero de piedra, mitad wireframe."""
    surf = pygame.Surface((28, 28), pygame.SRCALPHA)
    surf.fill(s.COLOR_PIEDRA, (2, 2, 12, 26))
    surf.fill(s.COLOR_PIX_CAPA, (4, 6, 8, 2))  # visera
    pygame.draw.rect(surf, s.COLOR_FALLO_VERDE, (14, 2, 12, 26), 1)
    pygame.draw.line(surf, s.COLOR_FALLO_VERDE, (14, 2), (26, 28))
    pygame.draw.line(surf, s.COLOR_FALLO_VERDE, (26, 2), (14, 28))
    return surf


def dino() -> pygame.Surface:
    """Silueta de bloques 48x52."""
    surf = pygame.Surface((48, 52), pygame.SRCALPHA)
    blocks = [(24, 0, 24, 16), (12, 16, 24, 20), (0, 20, 12, 8), (14, 36, 6, 16), (28, 36, 6, 16)]
    for rect in blocks:
        surf.fill(s.COLOR_DINOSAURIO, rect)
    surf.fill(s.COLOR_SIN_CONEXION_FONDO, (30, 4, 3, 3))  # ojo
    return surf


def heart() -> pygame.Surface:
    """Corazón de 8x8 píxeles."""
    rows = [".XX.XX..", "XXXXXXX.", "XXXXXXX.", ".XXXXX..", "..XXX...", "...X...."]
    surf = pygame.Surface((8, 8), pygame.SRCALPHA)
    for y, row in enumerate(rows, 1):
        for x, c in enumerate(row):
            if c == "X":
                surf.set_at((x, y), s.COLOR_PIX_CAPA)
    return surf


def floppy() -> pygame.Surface:
    """Disquete 16x16 para los checkpoints."""
    surf = pygame.Surface((T, T), pygame.SRCALPHA)
    surf.fill(s.COLOR_WINDOWS_AZUL, (2, 2, 12, 12))
    surf.fill(s.COLOR_PIEDRA, (5, 2, 6, 4))  # obturador metálico
    surf.fill(WHITE, (4, 8, 8, 6))  # etiqueta
    pygame.draw.rect(surf, s.COLOR_CONTORNO, (2, 2, 12, 12), 1)
    return surf


def build() -> dict[str, pygame.Surface]:
    """Devuelve {ruta relativa a general/recursos/: superficie}."""
    pygame.font.init()
    font = pygame.font.Font(None, 14)
    out: dict[str, pygame.Surface] = {}
    for anim, frames in PIX_ANIMATIONS.items():
        out[f"sprites/pix_{anim}.png"] = pix_strip(frames)
    for name, (color, letter) in ENEMIES.items():
        out[f"sprites/{name}.png"] = letter_square((T, T), color, letter, font)
    out["sprites/missing_guard.png"] = missing_texture((T, T))
    out["sprites/dino.png"] = dino()
    out["tiles/placeholder.png"] = tileset()
    out["sprites/heart.png"] = heart()
    small = pygame.font.Font(None, 10)
    out["sprites/fragment.png"] = letter_square((12, 12), s.COLOR_CONTORNO, "</>", small)
    out["sprites/checkpoint.png"] = floppy()
    out["sprites/test_guardian.png"] = guardian()
    for name, (color, letter) in DESKTOP_ICONS.items():
        out[f"ui/icon_{name}.png"] = letter_square((T, T), color, letter, font)
    return out


def main() -> None:
    images = build()
    for rel, surf in images.items():
        path = resource_path(rel, s.CARPETA_RECURSOS)
        path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(surf, str(path))
    print(f"{len(images)} placeholders generados en {s.CARPETA_RECURSOS}")


if __name__ == "__main__":
    main()
