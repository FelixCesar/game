"""Pix: máquina de estados, física de plataformas y colisiones AABB por ejes."""

from enum import Enum
from typing import Protocol

import pygame

import settings as s
from src.core.assets import Assets
from src.core.timer import Timer
from src.entities.entity import Animator, Entity
from src.world.tilemap import Tilemap


class Controls(Protocol):
    """Lo que Pix necesita del input (lo cumple `core.input.Input`)."""

    def held(self, action: str) -> bool: ...
    def pressed(self, action: str) -> bool: ...
    def released(self, action: str) -> bool: ...
    def axis_x(self) -> int: ...


class PlayerState(Enum):
    # ATTACK, HURT, DEAD y GLITCHING llegan en las fases 3 y 4
    IDLE = "idle"
    RUN = "run"
    JUMP = "jump"
    FALL = "fall"
    DASH = "dash"


def approach(value: float, target: float, step: float) -> float:
    """Mueve `value` hacia `target` como mucho `step`."""
    if value < target:
        return min(value + step, target)
    return max(value - step, target)


class Player(Entity):
    def __init__(self, spawn: tuple[float, float], assets: Assets | None = None) -> None:
        super().__init__(spawn[0], spawn[1], *s.PLAYER_HITBOX)
        self.spawn = pygame.Vector2(spawn)
        self.state = PlayerState.IDLE
        self.on_ground = False
        self.air_dashes = s.AIR_DASHES
        self.coyote = Timer(s.COYOTE_TIME)
        self.jump_buffer = Timer(s.JUMP_BUFFER)
        self.dash = Timer(s.DASH_TIME)
        self.dash_cooldown = Timer(s.DASH_COOLDOWN)
        self.drop_through = Timer(s.DROP_THROUGH_TIME)
        self.timers = (
            self.coyote,
            self.jump_buffer,
            self.dash,
            self.dash_cooldown,
            self.drop_through,
        )
        self.animations = (
            {st: Animator(assets.image(f"sprites/pix_{st.value}.png")) for st in PlayerState}
            if assets
            else {}
        )
        self.animator = self.animations.get(self.state)

    def respawn(self) -> None:
        # shortcut: en la fase 3 caer o tocar pinchos quita un corazón y usa el último checkpoint
        self.pos.update(self.spawn)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        self.vel.update(0, 0)
        self.dash.stop()

    def update(self, dt: float, inp: Controls, tilemap: Tilemap) -> None:
        for timer in self.timers:
            timer.update(dt)
        if inp.pressed("jump"):
            self.jump_buffer.start()

        if self.dash.active:
            self.vel.update(self.facing * s.DASH_SPEED, 0)
        else:
            self._run(dt, inp.axis_x())
            self._try_jump(inp, tilemap)
            if inp.released("jump") and self.vel.y < 0:
                self.vel.y *= s.JUMP_CUT_MULTIPLIER
            self.vel.y = min(self.vel.y + s.GRAVITY * dt, s.MAX_FALL_SPEED)
            if inp.pressed("dash"):
                self._try_dash()

        was_on_ground = self.on_ground
        self._move(dt, tilemap)
        if self.on_ground:
            self.air_dashes = s.AIR_DASHES
        elif was_on_ground and self.vel.y >= 0:
            self.coyote.start()  # salió del borde caminando, no saltando

        if tilemap.tiles_in("hazards", self.rect) or self.rect.top > tilemap.height:
            self.respawn()
        self._set_state(dt)

    def _run(self, dt: float, move: int) -> None:
        if move:
            self.facing = move
        if self.on_ground:
            rate = s.ACCEL_GROUND if move else s.DECEL_GROUND
        else:
            rate = s.ACCEL_AIR
        self.vel.x = approach(self.vel.x, move * s.RUN_SPEED, rate * dt)

    def _try_jump(self, inp: Controls, tilemap: Tilemap) -> None:
        if not self.jump_buffer.active:
            return
        if inp.held("down") and self.on_ground and self._on_platform_only(tilemap):
            self.drop_through.start()
            self.jump_buffer.stop()
        elif self.on_ground or self.coyote.active:
            self.vel.y = s.JUMP_VELOCITY
            self.jump_buffer.stop()
            self.coyote.stop()

    def _try_dash(self) -> None:
        if self.dash_cooldown.active or not (self.on_ground or self.air_dashes > 0):
            return
        if not self.on_ground:
            self.air_dashes -= 1
        self.dash.start()
        self.dash_cooldown.start()
        self.vel.update(self.facing * s.DASH_SPEED, 0)

    def _move(self, dt: float, tilemap: Tilemap) -> None:
        """Eje X y luego eje Y, resolviendo contra los tiles sólidos."""
        self.pos.x = max(0, min(self.pos.x + self.vel.x * dt, tilemap.width - self.rect.w))
        self.rect.x = round(self.pos.x)
        for tile in tilemap.solids_in(self.rect):
            if not self.rect.colliderect(tile):
                continue
            if self.vel.x > 0:
                self.rect.right = tile.left
            elif self.vel.x < 0:
                self.rect.left = tile.right
            self.pos.x = self.rect.x
            self.vel.x = 0

        prev_bottom = self.rect.bottom
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)
        for tile in tilemap.solids_in(self.rect):
            if not self.rect.colliderect(tile):
                continue
            if self.vel.y > 0:
                self.rect.bottom = tile.top
            elif self.vel.y < 0:
                self.rect.top = tile.bottom
            self.pos.y = self.rect.y
            self.vel.y = 0
        if self.vel.y >= 0 and not self.drop_through.active:
            for tile in tilemap.tiles_in("platforms", self.rect):
                if prev_bottom <= tile.top and self.rect.colliderect(tile):
                    self.rect.bottom = tile.top
                    self.pos.y = self.rect.y
                    self.vel.y = 0

        self.on_ground = self._ground_below(tilemap)
        if self.on_ground and self.vel.y > 0:
            self.vel.y = 0
            self.pos.y = self.rect.y

    def _feet(self) -> pygame.Rect:
        return pygame.Rect(self.rect.x, self.rect.bottom, self.rect.w, 1)

    def _ground_below(self, tilemap: Tilemap) -> bool:
        feet = self._feet()
        if tilemap.solids_in(feet):
            return True
        return not self.drop_through.active and any(
            t.top == self.rect.bottom for t in tilemap.tiles_in("platforms", feet)
        )

    def _on_platform_only(self, tilemap: Tilemap) -> bool:
        return not tilemap.solids_in(self._feet())

    def _set_state(self, dt: float) -> None:
        if self.dash.active:
            state = PlayerState.DASH
        elif not self.on_ground:
            state = PlayerState.JUMP if self.vel.y < 0 else PlayerState.FALL
        elif abs(self.vel.x) > 1:
            state = PlayerState.RUN
        else:
            state = PlayerState.IDLE
        if state != self.state:
            self.state = state
            self.animator = self.animations.get(state)
            if self.animator:
                self.animator.reset()
        if self.animator:
            self.animator.update(dt)
