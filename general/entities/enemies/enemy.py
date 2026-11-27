"""Base de los enemigos: vida, daño por contacto, parpadeo al recibir golpe y patrulla a pie."""

import pygame

import settings as s
from general.core.assets import Assets
from general.core.timer import Timer
from general.entities.entity import Animator, Entity
from general.world.tilemap import Tilemap


class Enemy(Entity):
    SPRITE = ""
    HP = s.PREDETERMINADO_ENEMIGO_VIDA
    SIZE = (12, 12)
    INVULNERABLE = False  # obstáculos como la antorcha: la espada no les hace nada

    def __init__(self, x: float, y: float, props: dict, assets: Assets | None = None) -> None:
        w, h = self.SIZE
        super().__init__(x, y, w, h)
        self.hp = self.HP
        self.damage = getattr(self, 'DAMAGE', s.DANO_ENEMIGOS)
        self.flash = Timer(s.ENEMIGO_DESTELLO_TIEMPO)
        self.spawned: list[Enemy] = []  # enemigos nuevos que la escena recoge (cactus, etc.)
        self.patrol_min = float(props.get("patrol_min", x - s.PREDETERMINADO_PATRULLA))
        self.patrol_max = float(props.get("patrol_max", x + s.PREDETERMINADO_PATRULLA))
        if assets and self.SPRITE:
            self.animator = Animator(assets.image(f"sprites/{self.SPRITE}.png"))

    def take_hit(self, damage: int) -> None:
        if self.INVULNERABLE:
            return
        self.hp -= damage
        self.flash.start()
        if self.hp <= 0:
            self.alive = False

    # Ganchos para jefes: la escena los consulta para todos los enemigos.
    def can_be_hit(self, player: Entity) -> bool:
        return True

    def attack_rect(self) -> pygame.Rect | None:
        """Hitbox de un ataque aparte del contacto (p. ej. un tajo)."""
        return None

    def blocker(self) -> pygame.Rect | None:
        """Zona sólida para Pix salvo con Clip (p. ej. un escudo)."""
        return None

    def update(self, dt: float, player: Entity, tilemap: Tilemap) -> None:
        self.flash.update(dt)
        if self.animator:
            self.animator.update(dt)

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        if not self.flash.active:
            super().draw(surface, offset)

    def walk(self, dt: float, speed: float, tilemap: Tilemap) -> None:
        """Camina en `facing` con gravedad; gira en paredes, bordes y límites de patrulla."""
        self.pos.x += self.facing * speed * dt
        self.rect.x = round(self.pos.x)
        ahead = pygame.Rect(
            self.rect.right if self.facing > 0 else self.rect.left - 1, self.rect.bottom, 1, 1
        )
        blocked = tilemap.solids_in(self.rect) or not (
            tilemap.solids_in(ahead) or tilemap.tiles_in("platforms", ahead)
        )
        out_of_patrol = not self.patrol_min <= self.pos.x <= self.patrol_max
        if blocked or out_of_patrol:
            self.pos.x -= self.facing * speed * dt
            self.rect.x = round(self.pos.x)
            self.facing = -self.facing
        self.fall(dt, tilemap)

    def move_x(self, dx: float, tilemap: Tilemap) -> bool:
        """Mueve en X sin atravesar sólidos. Devuelve True si chocó."""
        self.pos.x += dx
        self.rect.x = round(self.pos.x)
        hit = False
        for tile in tilemap.solids_in(self.rect):
            if dx > 0:
                self.rect.right = tile.left
            elif dx < 0:
                self.rect.left = tile.right
            self.pos.x = self.rect.x
            hit = True
        return hit

    def fall(self, dt: float, tilemap: Tilemap) -> None:
        """Gravedad y aterrizaje sobre sólidos y plataformas."""
        self.vel.y = min(self.vel.y + s.GRAVEDAD * dt, s.VELOCIDAD_CAIDA_MAXIMA)
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)
        for tile in tilemap.solids_in(self.rect) + tilemap.tiles_in("platforms", self.rect):
            if self.vel.y > 0 and self.rect.colliderect(tile):
                self.rect.bottom = tile.top
                self.pos.y = self.rect.y
                self.vel.y = 0
