"""NPC con diálogo (Aldeano Lorem). Se habla con ↑ estando cerca."""

from general.core.assets import Assets
from general.entities.entity import Animator, Entity


class Npc(Entity):
    def __init__(
        self, x: float, y: float, kind: str, dialog_id: str, assets: Assets | None = None
    ) -> None:
        super().__init__(x, y, 16, 16)
        self.dialog_id = dialog_id
        if assets:
            self.animator = Animator(assets.image(f"sprites/npc_{kind}.png"))
