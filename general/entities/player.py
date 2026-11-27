"""Pix: máquina de estados, física de plataformas y colisiones AABB por ejes."""

from enum import Enum
from typing import Protocol

import random

import pygame

import settings as s
from general.core.assets import Assets
from general.core.timer import Timer
from general.entities.entity import Animator, Entity
from general.glitches import GLITCHES
from general.glitches.base_glitch import BaseGlitch
from general.glitches.stability import Stability
from general.world.tilemap import Tilemap


class Controls(Protocol):
    """Lo que Pix necesita del input (lo cumple `core.input.Input`)."""

    def held(self, action: str) -> bool: ...
    def pressed(self, action: str) -> bool: ...
    def released(self, action: str) -> bool: ...
    def axis_x(self) -> int: ...


class PlayerState(Enum):
    """El valor es el nombre de la tira de sprites `pix_<valor>.png`."""

    IDLE = "idle"
    RUN = "run"
    JUMP = "jump"
    FALL = "fall"
    DASH = "dash"
    ATTACK = "attack"
    HURT = "hurt"
    DEAD = "death"
    GLITCHING = "glitch"


# La tira de ataque se reproduce entera durante el golpe
ATTACK_ANIM_FPS = 4 / s.ESPADA_ACTIVO_TIEMPO


def approach(value: float, target: float, step: float) -> float:
    """Mueve `value` hacia `target` como mucho `step`."""
    if value < target:
        return min(value + step, target)
    return max(value - step, target)


class Player(Entity):
    def __init__(self, spawn: tuple[float, float], assets: Assets | None = None) -> None:
        super().__init__(spawn[0], spawn[1], *s.CAJA_COLISION_JUGADOR)
        self.spawn = pygame.Vector2(spawn)
        self.speed_multiplier = 1.0
        self.jump_multiplier = 1.0
        self.gravity_multiplier = 1.0
        self.dash_multiplier = 1.0
        self.state = PlayerState.IDLE
        self.on_ground = False
        self.jumped_this_frame = False
        self.dashed_this_frame = False
        self.air_dashes = s.IMPULSOS_AEREOS
        self.coyote = Timer(s.TOLERANCIA_SALTO_BORDE)
        self.jump_buffer = Timer(s.TOLERANCIA_PULSACION_SALTO)
        self.dash = Timer(s.DURACION_IMPULSO)
        self.dash_cooldown = Timer(s.RECARGA_IMPULSO)
        self.drop_through = Timer(s.DESCENSO_ATRAVESAR_TIEMPO)
        # Combate
        self.hp = s.VIDA_MAXIMA
        self.attack = Timer(s.ESPADA_ACTIVO_TIEMPO)
        self.attack_cooldown = Timer(s.RECARGA_ATAQUE)
        self.combo_window = Timer(s.ESPADA_ACTIVO_TIEMPO + s.COMBO_VENTANA)
        self.combo_step = 0
        self.hit_ids: set[int] = set()  # enemigos ya golpeados en este tajo
        self.hurt = Timer(s.HERIDA_TIEMPO)
        self.invincible = Timer(s.INVENCIBILIDAD_TIEMPO)
        # Glitches
        self.stability = Stability()
        self.stun = Timer(s.ESTABILIDAD_ATURDIMIENTO_TIEMPO)
        self.glitches: list[BaseGlitch] = []
        self.equipped = 0
        self.clipping = False  # lo activa Clip: ignora glitch_walls
        self.god_mode = False  # F3: sin daño (lo fija LevelScene)
        self.loose_pixels = False  # desde el Acto 2 Pix "ya no pertenece a su juego"
        self.auto_run_speed: float | None = None  # Sin Conexión: corre solo a esta velocidad
        self.timers = (
            self.coyote,
            self.jump_buffer,
            self.dash,
            self.dash_cooldown,
            self.drop_through,
            self.attack,
            self.attack_cooldown,
            self.combo_window,
            self.hurt,
            self.invincible,
            self.stun,
        )
        self.animations = {}
        if assets:
            for st in PlayerState:
                strip = assets.image(f"sprites/pix_{st.value}.png")
                fps = ATTACK_ANIM_FPS if st is PlayerState.ATTACK else s.FOTOGRAMAS_ANIMACION
                self.animations[st] = Animator(strip, fps, loop=st is not PlayerState.DEAD)
        self.animator = self.animations.get(self.state)

    @property
    def dead(self) -> bool:
        return self.hp <= 0

    def respawn(self) -> None:
        """Vuelve a `spawn` (el último checkpoint) sin cambiar la vida."""
        self.pos.update(self.spawn)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        self.vel.update(0, 0)
        self.dash.stop()

    def heal(self, amount: int = s.VIDA_MAXIMA) -> None:
        self.hp = min(s.VIDA_MAXIMA, self.hp + amount)

    def take_damage(self, amount: int, source_x: float) -> bool:
        """Resta vida y empuja a Pix lejos de `source_x`. False si estaba invencible o muerto."""
        if self.dead or self.invincible.active:
            return False
        self.hp = max(0, self.hp - amount)
        away = 1 if self.rect.centerx >= source_x else -1
        self.vel.update(away * s.RETROCESO[0], s.RETROCESO[1])
        self.dash.stop()
        self.attack.stop()
        self.hurt.start()
        self.invincible.start()
        return True

    def unlock(self, name: str) -> None:
        if name in GLITCHES and all(g.name != name for g in self.glitches):
            self.glitches.append(GLITCHES[name]())

    @property
    def glitch(self) -> BaseGlitch | None:
        """Glitch equipado."""
        return self.glitches[self.equipped] if self.glitches else None

    def _use_glitch(self, tilemap: Tilemap) -> None:
        glitch = self.glitch
        if glitch and glitch.try_activate(self, tilemap):
            if self.stability.spend(glitch.stability_cost):
                # barra a 0: aturdido y pierde un corazón
                self.stun.start()
                self.vel.x = 0
                if not self.god_mode:
                    self.hp = max(0, self.hp - s.ESTABILIDAD_ATURDIMIENTO_DANO)

    def sword_rect(self) -> pygame.Rect | None:
        """Hitbox de la espada delante de Pix mientras el tajo está activo."""
        if not self.attack.active:
            return None
        w, h = s.ESPADA_CAJA_COLISION
        x = self.rect.right if self.facing > 0 else self.rect.left - w
        return pygame.Rect(x, self.rect.centery - h // 2, w, h)

    def update(self, dt: float, inp: Controls, tilemap: Tilemap) -> None:
        self.jumped_this_frame = self.dashed_this_frame = False
        for timer in self.timers:
            timer.update(dt)
        self.stability.update(dt)
        for glitch in self.glitches:
            glitch.update(dt, self, tilemap)
        if inp.pressed("jump"):
            self.jump_buffer.start()

        if self.dash.active:
            self.vel.update(self.facing * s.VELOCIDAD_IMPULSO * self.dash_multiplier, 0)
        elif self.dead or self.hurt.active or self.stun.active:
            # sin control: solo gravedad y frenado
            if self.on_ground and not self.hurt.active:
                self.vel.x = approach(self.vel.x, 0, s.DESACELERACION_SUELO * dt)
            self.vel.y = min(self.vel.y + s.GRAVEDAD * self.gravity_multiplier * dt, s.VELOCIDAD_CAIDA_MAXIMA)
        else:
            move = inp.axis_x()
            if self.stability.micro_error == "invert":
                move = -move
            self._run(dt, move)
            self._try_jump(inp, tilemap)
            if inp.released("jump") and self.vel.y < 0:
                self.vel.y *= s.SALTO_CORTE_MULTIPLICADOR
            self.vel.y = min(self.vel.y + s.GRAVEDAD * self.gravity_multiplier * dt, s.VELOCIDAD_CAIDA_MAXIMA)
            if inp.pressed("dash"):
                self._try_dash()
            if inp.pressed("attack"):
                self._try_attack()
            if self.glitches and inp.pressed("next_glitch"):
                self.equipped = (self.equipped + 1) % len(self.glitches)
            if self.glitches and inp.pressed("prev_glitch"):
                self.equipped = (self.equipped - 1) % len(self.glitches)
            if inp.pressed("glitch"):
                self._use_glitch(tilemap)

        was_on_ground = self.on_ground
        self._move(dt, tilemap)
        if self.on_ground:
            self.air_dashes = s.IMPULSOS_AEREOS
        elif was_on_ground and self.vel.y >= 0:
            self.coyote.start()  # salió del borde caminando, no saltando
        self._set_state(dt)

    def _try_attack(self) -> None:
        """Hasta 3 tajos encadenados; el cooldown solo se aplica al cerrar el combo."""
        if self.attack.active or self.attack_cooldown.active:
            return
        self.combo_step = self.combo_step + 1 if self.combo_window.active else 1
        self.attack.start()
        self.hit_ids.clear()
        if self.combo_step >= s.COMBO_MAXIMO:
            self.combo_step = 0
            self.combo_window.stop()
            self.attack_cooldown.start(s.ESPADA_ACTIVO_TIEMPO + s.RECARGA_ATAQUE)
        else:
            self.combo_window.start()

    def _run(self, dt: float, move: int) -> None:
        if self.auto_run_speed:
            self.facing = 1
            self.vel.x = self.auto_run_speed * s.MULTIPLICADOR_VELOCIDAD_JUGADOR * self.speed_multiplier
            return
        if move:
            self.facing = move
        if self.on_ground:
            rate = s.ACELERACION_SUELO if move else s.DESACELERACION_SUELO
        else:
            rate = s.ACELERACION_AIRE
        self.vel.x = approach(self.vel.x, move * s.VELOCIDAD_CAMINAR * s.MULTIPLICADOR_VELOCIDAD_JUGADOR * self.speed_multiplier, rate * dt)

    def _try_jump(self, inp: Controls, tilemap: Tilemap) -> None:
        if not self.jump_buffer.active:
            return
        if inp.held("down") and self.on_ground and self._on_platform_only(tilemap):
            self.drop_through.start()
            self.jump_buffer.stop()
        elif self.on_ground or self.coyote.active:
            self.vel.y = s.FUERZA_SALTO * self.jump_multiplier
            self.jumped_this_frame = True
            self.jump_buffer.stop()
            self.coyote.stop()

    def _try_dash(self) -> None:
        if self.dash_cooldown.active or not (self.on_ground or self.air_dashes > 0):
            return
        if not self.on_ground:
            self.air_dashes -= 1
        self.dash.start()
        self.dashed_this_frame = True
        self.dash_cooldown.start()
        self.vel.update(self.facing * s.VELOCIDAD_IMPULSO * self.dash_multiplier, 0)

    def _move(self, dt: float, tilemap: Tilemap) -> None:
        """Eje X y luego eje Y, resolviendo contra los tiles sólidos."""
        self.pos.x = max(0, min(self.pos.x + self.vel.x * dt, tilemap.width - self.rect.w))
        self.rect.x = round(self.pos.x)
        for tile in tilemap.solids_in(self.rect, not self.clipping):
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
        for tile in tilemap.solids_in(self.rect, not self.clipping):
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
        if tilemap.solids_in(feet, not self.clipping):
            return True
        return not self.drop_through.active and any(
            t.top == self.rect.bottom for t in tilemap.tiles_in("platforms", feet)
        )

    def _on_platform_only(self, tilemap: Tilemap) -> bool:
        return not tilemap.solids_in(self._feet(), not self.clipping)

    def _set_state(self, dt: float) -> None:
        if self.dead:
            state = PlayerState.DEAD
        elif self.hurt.active or self.stun.active:
            state = PlayerState.HURT
        elif self.dash.active:
            state = PlayerState.DASH
        elif self.clipping:
            state = PlayerState.GLITCHING
        elif self.attack.active:
            state = PlayerState.ATTACK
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

    def draw(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        """Parpadea mientras es invencible."""
        if self.invincible.active and not self.dead:
            if int(self.invincible.remaining / s.PARPADEO_INTERVALO) % 2:
                return
        super().draw(surface, offset)
        if self.loose_pixels:
            area = self.rect.inflate(8, 8).move(-offset[0], -offset[1])
            colors = (s.COLOR_FALLO_MAGENTA, s.COLOR_FALLO_CIAN, s.COLOR_FALLO_VERDE)
            for _ in range(s.SUELTOS_PIXELES):
                x = random.randrange(area.left, area.right)
                y = random.randrange(area.top, area.bottom)
                surface.fill(random.choice(colors), (x, y, 1, 1))
