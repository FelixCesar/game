"""Frames originales compartidos por selector y presentación jugable."""
from general.core.resources import resource_path

import json
from typing import TYPE_CHECKING

import pygame

import settings as s

from general.core.assets import Assets
from general.core.save import CHARACTERS
from general.core.timer import Timer

if TYPE_CHECKING:
    from general.entities.player import Player

CHARACTER_STATES = (
    "idle", "run", "jump", "fall", "dash", "attack", "attack2", "attack3",
    "hurt", "death", "glitch",
)


def character_frame(
    animations: dict, player: "Player", reduce_effects: bool, death_timer: Timer | None = None
) -> tuple[pygame.Surface, int, int]:
    """Elige la misma pose detallada en el mundo y el escritorio."""
    state = "death" if player.dead else player.state.value
    if state not in animations:
        state = "idle"
    if state == "attack":
        state = "attack2" if player.combo_step == 2 else (
            "attack" if player.combo_step == 1 else "attack3"
        )
    frames, height = animations[state]
    if state == "death":
        progress = 1 - death_timer.remaining / death_timer.duration if death_timer else 0
        index = max(0, min(len(frames) - 1, int(progress * len(frames))))
    elif state == "glitch":
        clip = next((g for g in player.glitches if g.name == "clip" and g.active), None)
        progress = 1 - clip.active_timer.remaining / clip.duration if clip else 0
        index = max(0, min(len(frames) - 1, int(progress * len(frames))))
    elif state in ("dash", "attack", "attack2", "attack3", "hurt"):
        timer = player.dash if state == "dash" else (
            player.hurt if state == "hurt" else player.attack
        )
        progress = 1 - timer.remaining / timer.duration
        index = max(0, min(len(frames) - 1, int(progress * len(frames))))
    elif state == "jump":
        index = int(player.vel.y >= s.FUERZA_SALTO * s.AIRE_POSE_VELOCIDAD_FRACCION)
    elif state == "fall":
        index = int(player.vel.y >= s.VELOCIDAD_CAIDA_MAXIMA * s.AIRE_POSE_VELOCIDAD_FRACCION)
    else:
        time = player.animator.time if player.animator else 0
        if state == "idle" and reduce_effects:
            time = 0
        fps = s.FOTOGRAMAS_ANIMACION if state == "run" else s.REPOSO_ANIMACION_FOTOGRAMAS_SEGUNDO
        index = int(time * fps) % len(frames)
    image, pivot = frames[index]
    return image, pivot, height


def draw_character(
    surface: pygame.Surface, frame: tuple[pygame.Surface, int, int],
    feet: tuple[float, float], height: float, facing: int = 1,
) -> pygame.Rect:
    """Escala la fuente directamente al destino y devuelve su área visual."""
    image, pivot, reference = frame
    ratio = height / reference
    image = pygame.transform.scale(image, (
        max(1, round(image.get_width() * ratio)), max(1, round(image.get_height() * ratio))
    ))
    pivot = round(pivot * ratio)
    if facing < 0:
        image = pygame.transform.flip(image, True, False)
        pivot = image.get_width() - pivot
    rect = image.get_rect(topleft=(round(feet[0]) - pivot, round(feet[1]) - image.get_height()))
    surface.blit(image, rect)
    return rect


def draw_loose_pixels(
    surface: pygame.Surface, body: pygame.Rect, time: float, scale: float,
    reduce_effects: bool, blocked: tuple | list = (),
) -> None:
    """Pocos píxeles fuera del cuerpo y de las zonas de interacción; sin azar por frame."""
    phase = 0 if reduce_effects else int(time * 5) % 3
    size = max(1, round(scale))
    colors = (s.COLOR_FALLO_CIAN, s.COLOR_FALLO_MAGENTA, s.COLOR_PIX_PENACHO)
    for index in range(s.SUELTOS_PIXELES):
        left = index % 2 == 0
        x = body.left - 3 * size if left else body.right + 2 * size
        y = body.top + round(body.h * (index + 1) / (s.SUELTOS_PIXELES + 1))
        rect = pygame.Rect(x, y + (phase - 1) * size, size, size)
        if not rect.colliderect(body) and not any(rect.colliderect(area) for area in blocked):
            surface.fill(colors[index % len(colors)], rect)


def animation_frames(
    assets: Assets, character: str, state: str
) -> tuple[list[tuple[pygame.Surface, int]], int]:
    """Carga regiones originales y altura de referencia común para su presentación."""
    if character not in CHARACTERS:
        raise ValueError("Protagonista no reconocido")
    states = {
        "run": ("caminar", 6), "idle": ("reposo", 4),
        "jump": ("aereo", 2), "fall": ("aereo", 2),
        "dash": ("dash", 3),
        "attack": ("ataque1", 4),
        "attack2": ("ataque2", 4),
        "attack3": ("ataque3", 4),
        "hurt": ("dano", 2),
        "death": ("muerte", 6),
        "glitch": ("clip", 3),
    }
    if state not in states:
        raise ValueError("Animación no reconocida")
    stem, count = states[state]
    source = assets.image(f"art/personajes/{character}_{stem}_fuente_v1.png")
    data = json.loads(
        (resource_path(f'art/personajes/{stem}_encuadres_v1.json', assets.root)).read_text("utf-8")
    )
    if source.get_size() != (2172, 724) or not isinstance(data, dict):
        raise ValueError("Fuente de personaje incompatible")
    frames = data.get(character)
    reference_height = 403
    if state in ("jump", "fall"):
        frames = frames.get(state) if isinstance(frames, dict) else None
    if state != "run":
        if not isinstance(frames, dict):
            raise ValueError("Encuadres de animación incompatibles")
        reference_height = frames.get("reference_height")
        frames = frames.get("frames")
    if not isinstance(reference_height, int) or not 0 < reference_height <= source.get_height():
        raise ValueError("Altura de referencia inválida")
    if not isinstance(frames, list) or len(frames) != count:
        raise ValueError("Cantidad de poses incompatible")
    try:
        if any(item["pivot"][1] != item["box"][1] + item["box"][3] for item in frames):
            raise ValueError("La base vertical no coincide con el encuadre")
        regions = [
            (source.subsurface(item["box"]), item["pivot"][0] - item["box"][0])
            for item in frames
        ]
        if reference_height < max(image.get_height() for image, _ in regions):
            raise ValueError("La altura de referencia recortaría la animación")
        if any(not 0 <= pivot < image.get_width() for image, pivot in regions):
            raise ValueError("El apoyo horizontal queda fuera del frame")
        return regions, reference_height
    except (KeyError, TypeError, IndexError) as error:
        raise ValueError("Encuadres del personaje inválidos") from error
