"""Lee la capa de objetos del mapa y crea las entidades."""

import logging
from dataclasses import dataclass, field

from src.core.assets import Assets
from src.entities.enemies.bat import Bat
from src.entities.enemies.enemy import Enemy
from src.entities.enemies.missing_guard import MissingGuard
from src.entities.enemies.slime import Slime
from src.entities.interactables import Checkpoint, Trigger
from src.entities.pickup import Pickup
from src.world.tilemap import Tilemap

log = logging.getLogger(__name__)

ENEMIES: dict[str, type[Enemy]] = {"slime": Slime, "bat": Bat, "missing_guard": MissingGuard}


@dataclass
class LevelEntities:
    spawn: tuple[float, float] = (16.0, 16.0)
    enemies: list[Enemy] = field(default_factory=list)
    pickups: list[Pickup] = field(default_factory=list)
    checkpoints: list[Checkpoint] = field(default_factory=list)
    triggers: list[Trigger] = field(default_factory=list)


def find_spawn(tilemap: Tilemap) -> tuple[float, float]:
    """Esquina superior izquierda del objeto `player_spawn`."""
    for obj in tilemap.objects:
        if obj.type == "player_spawn":
            return float(obj.rect.x), float(obj.rect.y)
    log.warning("El mapa no tiene player_spawn; Pix aparece en la esquina")
    return 16.0, 16.0


def build_entities(
    tilemap: Tilemap, level_id: str, collected: set[str], assets: Assets | None = None
) -> LevelEntities:
    """Los pickups cuyo id "nivel:id" está en `collected` no se vuelven a crear."""
    out = LevelEntities(spawn=find_spawn(tilemap))
    for obj in tilemap.objects:
        props = obj.properties
        if obj.type == "enemy":
            cls = ENEMIES.get(props.get("kind", ""))
            if not cls:
                log.warning("Enemigo desconocido: %s", props.get("kind"))
                continue
            # apoyado en la base del objeto de Tiled
            out.enemies.append(cls(obj.rect.x, obj.rect.bottom - cls.SIZE[1], props, assets))
        elif obj.type == "pickup":
            pickup_id = f"{level_id}:{props.get('pickup_id', f'{obj.rect.x},{obj.rect.y}')}"
            if pickup_id not in collected:
                kind = props.get("kind", "heart")
                out.pickups.append(Pickup(obj.rect.x, obj.rect.y, kind, pickup_id, assets))
        elif obj.type == "checkpoint":
            out.checkpoints.append(Checkpoint(obj.rect.x, obj.rect.bottom - 16, assets))
        elif obj.type == "trigger":
            out.triggers.append(Trigger(obj.rect, props.get("event", "")))
        elif obj.type != "player_spawn":
            log.info("Objeto aún no soportado: %s", obj.type)
    return out
