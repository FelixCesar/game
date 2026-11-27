"""Base de los glitches: coste de estabilidad, duración y cooldown."""

from __future__ import annotations

from typing import TYPE_CHECKING

from general.core.timer import Timer

if TYPE_CHECKING:
    from general.entities.player import Player
    from general.world.tilemap import Tilemap


class BaseGlitch:
    name = ""
    label = ""  # texto del HUD
    stability_cost = 0.0
    duration = 0.0
    cooldown = 0.0

    def __init__(self) -> None:
        self.active_timer = Timer(self.duration)
        self.cooldown_timer = Timer(self.cooldown)

    @property
    def active(self) -> bool:
        return self.active_timer.active

    @property
    def ready(self) -> bool:
        return not self.active and not self.cooldown_timer.active

    def try_activate(self, player: Player, level: Tilemap) -> bool:
        if not self.ready:
            return False
        self.active_timer.start()
        self.cooldown_timer.start()
        self.activate(player, level)
        return True

    def update(self, dt: float, player: Player, level: Tilemap) -> None:
        was_active = self.active
        self.active_timer.update(dt)
        self.cooldown_timer.update(dt)
        if was_active and not self.active:
            self.deactivate(player, level)

    def activate(self, player: Player, level: Tilemap) -> None:
        pass

    def deactivate(self, player: Player, level: Tilemap) -> None:
        pass
