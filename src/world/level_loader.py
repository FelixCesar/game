"""Lee la capa de objetos del mapa y crea las entidades."""

import logging

from src.world.tilemap import Tilemap

log = logging.getLogger(__name__)


def find_spawn(tilemap: Tilemap) -> tuple[float, float]:
    """Esquina superior izquierda del objeto `player_spawn`."""
    for obj in tilemap.objects:
        if obj.type == "player_spawn":
            return float(obj.rect.x), float(obj.rect.y)
    log.warning("El mapa no tiene player_spawn; Pix aparece en la esquina")
    return 16.0, 16.0
