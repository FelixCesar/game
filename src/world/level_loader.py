"""Lee la capa de objetos del mapa y crea las entidades."""

import logging
from dataclasses import dataclass, field

import pygame

import settings as s
from src.core.assets import Assets
from src.entities.bosses.boss_base import BossBase
from src.entities.bosses.chrome_dino import ChromeDino
from src.entities.bosses.test_guardian import TestGuardian
from src.entities.enemies.bat import Bat
from src.entities.enemies.cactus import Cactus
from src.entities.enemies.enemy import Enemy
from src.entities.enemies.loose_letter import LooseLetter
from src.entities.enemies.missing_guard import MissingGuard
from src.entities.enemies.pterodactyl import Pterodactyl
from src.entities.enemies.slime import Slime
from src.entities.enemies.torch import Torch
from src.entities.interactables import (
    Antenna,
    Chaser,
    Checkpoint,
    Exit,
    LetterKey,
    Sign,
    Trigger,
)
from src.entities.npc import Npc
from src.entities.pickup import Pickup
from src.world.tilemap import Tilemap

log = logging.getLogger(__name__)

ENEMIES: dict[str, type[Enemy]] = {
    "slime": Slime,
    "bat": Bat,
    "missing_guard": MissingGuard,
    "torch": Torch,
    "letter": LooseLetter,
    "cactus": Cactus,
    "pterodactyl": Pterodactyl,
}
BOSSES: dict[str, type[BossBase]] = {"test_guardian": TestGuardian, "chrome_dino": ChromeDino}
LETTER_FONT = 14


@dataclass
class LevelEntities:
    spawn: tuple[float, float] = (16.0, 16.0)
    enemies: list[Enemy] = field(default_factory=list)
    pickups: list[Pickup] = field(default_factory=list)
    checkpoints: list[Checkpoint] = field(default_factory=list)
    triggers: list[Trigger] = field(default_factory=list)
    talkers: list[Npc | Sign] = field(default_factory=list)
    exits: list[Exit] = field(default_factory=list)
    camera_locks: list[pygame.Rect] = field(default_factory=list)
    bosses: list[BossBase] = field(default_factory=list)  # también están en `enemies`
    letter_keys: list[LetterKey] = field(default_factory=list)  # ordenadas por `order`
    chasers: list[Chaser] = field(default_factory=list)
    antennas: list[Antenna] = field(default_factory=list)  # ordenadas por `order`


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
        if obj.type in ("enemy", "boss"):
            cls = (ENEMIES if obj.type == "enemy" else BOSSES).get(props.get("kind", ""))
            if not cls:
                log.warning("%s desconocido: %s", obj.type, props.get("kind"))
                continue
            # apoyado en la base del objeto de Tiled
            enemy = cls(obj.rect.x, obj.rect.bottom - cls.SIZE[1], props, assets)
            out.enemies.append(enemy)
            if isinstance(enemy, BossBase):
                out.bosses.append(enemy)
        elif obj.type == "pickup":
            pickup_id = f"{level_id}:{props.get('pickup_id', f'{obj.rect.x},{obj.rect.y}')}"
            if pickup_id not in collected:
                kind = props.get("kind", "heart")
                out.pickups.append(Pickup(obj.rect.x, obj.rect.y, kind, pickup_id, assets))
        elif obj.type == "checkpoint":
            out.checkpoints.append(Checkpoint(obj.rect.x, obj.rect.bottom - 16, assets))
        elif obj.type == "trigger":
            out.triggers.append(Trigger(obj.rect, props.get("event", "")))
        elif obj.type == "npc":
            kind, dialog_id = props.get("kind", ""), props.get("dialog_id", "")
            out.talkers.append(Npc(obj.rect.x, obj.rect.bottom - 16, kind, dialog_id, assets))
        elif obj.type == "sign":
            sign = Sign(obj.rect.x, obj.rect.bottom - 16, props.get("dialog_id", ""), assets)
            out.talkers.append(sign)
        elif obj.type == "exit":
            out.exits.append(Exit(obj.rect, props.get("target", "")))
        elif obj.type == "camera_lock":
            out.camera_locks.append(obj.rect)
        elif obj.type == "letter_key":
            font = assets.font(None, LETTER_FONT) if assets else None
            letter, order = props.get("letter", "?"), int(props.get("order", 0))
            y = obj.rect.bottom - LetterKey.SIZE[1]
            out.letter_keys.append(LetterKey(obj.rect.x, y, letter, order, font))
        elif obj.type == "chaser":
            speed = float(props.get("speed", s.CHASER_SPEED))
            out.chasers.append(Chaser(obj.rect.y, speed, float(props.get("stop_y", 0))))
        elif obj.type == "antenna":
            y = obj.rect.bottom - s.ANTENNA_SIZE[1]
            out.antennas.append(Antenna(obj.rect.x, y, int(props.get("order", 0))))
        elif obj.type != "player_spawn":
            log.info("Objeto aún no soportado: %s", obj.type)
    out.letter_keys.sort(key=lambda k: k.order)
    out.antennas.sort(key=lambda a: a.order)
    return out
