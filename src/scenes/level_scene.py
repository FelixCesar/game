"""Escena genérica de nivel de plataformas: carga un .tmx, Pix, enemigos, pickups y checkpoints."""

import pygame

import settings as s
from src.core import save
from src.core.camera import Camera
from src.core.timer import Timer
from src.entities.player import Player
from src.scenes.base_scene import Scene
from src.scenes.death_scene import DeathScene
from src.scenes.pause_scene import PauseScene
from src.ui.hud import Hud
from src.world.level_loader import build_entities
from src.world.tilemap import BEHIND_PLAYER, IN_FRONT, Tilemap


class LevelScene(Scene):
    def __init__(self, game, level_id: str) -> None:
        super().__init__(game)
        self.level_id = level_id
        self.checkpoint: tuple[float, float] | None = None
        self.hud = Hud(game.assets)
        self.death_timer = Timer(s.DEATH_DELAY)
        self._load()

    # --- Carga y reinicios ---

    def _load(self) -> None:
        """Recrea mapa y entidades; Pix aparece en el último checkpoint si lo hay."""
        self.tilemap = Tilemap.from_tmx(s.MAPS_DIR / f"{self.level_id}.tmx")
        collected = set(self.game.save["fragments"])
        entities = build_entities(self.tilemap, self.level_id, collected, self.game.assets)
        self.enemies = entities.enemies
        self.pickups = entities.pickups
        self.checkpoints = entities.checkpoints
        self.player = Player(self.checkpoint or entities.spawn, self.game.assets)
        for cp in self.checkpoints:
            cp.active = cp.respawn_point == self.checkpoint
        self.fragments_total = s.FRAGMENTS_PER_LEVEL
        self.camera = Camera(self.tilemap.width, self.tilemap.height)
        self.camera.update(self.player.rect, 0, snap=True)
        self.dying = False

    def retry(self) -> None:
        self._load()

    def restart(self) -> None:
        self.checkpoint = None
        self._load()

    def debug_reload(self) -> None:
        self._load()

    @property
    def fragments_collected(self) -> int:
        prefix = f"{self.level_id}:"
        return sum(1 for f in self.game.save["fragments"] if f.startswith(prefix))

    # --- Bucle ---

    def update(self, dt: float) -> None:
        if self.game.input.pressed("pause") and not self.player.dead:
            self.game.scenes.push(PauseScene(self.game, self))
            return
        player = self.player
        player.update(dt, self.game.input, self.tilemap)
        self._combat(dt)
        self._hazards()
        self._collect(dt)
        self.camera.update(player.rect, dt)

        if player.dead:
            if not self.dying:
                self.dying = True
                self.death_timer.start()
            self.death_timer.update(dt)
            if not self.death_timer.active:
                self.game.scenes.push(DeathScene(self.game, self))

    def _hurt(self, amount: int, source_x: float) -> None:
        if self.game.debug["infinite_life"]:
            return
        if self.player.take_damage(amount, source_x):
            self.game.audio.play_sfx("hurt.wav")

    def _combat(self, dt: float) -> None:
        player = self.player
        sword = player.sword_rect()
        for enemy in self.enemies:
            enemy.update(dt, player, self.tilemap)
            if sword and id(enemy) not in player.hit_ids and sword.colliderect(enemy.rect):
                player.hit_ids.add(id(enemy))
                enemy.take_hit(s.SWORD_DAMAGE)
                self.game.audio.play_sfx("sword.wav")
            elif enemy.alive and enemy.rect.colliderect(player.rect):
                self._hurt(enemy.damage, enemy.rect.centerx)
        self.enemies = [e for e in self.enemies if e.alive]

    def _hazards(self) -> None:
        player = self.player
        for tile in self.tilemap.tiles_in("hazards", player.rect):
            self._hurt(s.HAZARD_DAMAGE, tile.centerx)
            break
        if player.rect.top > self.tilemap.height and not player.dead:
            if not self.game.debug["infinite_life"]:
                player.hp = max(0, player.hp - s.FALL_DAMAGE)
            player.respawn()

    def _collect(self, dt: float) -> None:
        player = self.player
        for pickup in self.pickups:
            pickup.update(dt)
            if not pickup.rect.colliderect(player.rect) or player.dead:
                continue
            pickup.alive = False
            self.game.audio.play_sfx("pickup.wav")
            if pickup.kind == "heart":
                player.heal(1)
            else:
                self.game.save["fragments"].append(pickup.pickup_id)
        self.pickups = [p for p in self.pickups if p.alive]

        for cp in self.checkpoints:
            if cp.rect.colliderect(player.rect) and not player.dead:
                player.heal()
                if not cp.active:
                    self._activate(cp)

    def _activate(self, checkpoint) -> None:
        for cp in self.checkpoints:
            cp.active = cp is checkpoint
        self.checkpoint = checkpoint.respawn_point
        self.player.spawn.update(self.checkpoint)
        self.game.save["level"] = self.level_id
        save.write(self.game.save)
        self.game.audio.play_sfx("checkpoint.wav")

    # --- Dibujo ---

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(s.COLOR_SKY)
        offset = self.camera.offset
        self.tilemap.draw(surface, offset, BEHIND_PLAYER)
        for entity in (*self.checkpoints, *self.pickups, *self.enemies):
            entity.draw(surface, offset)
        self.player.draw(surface, offset)
        self.tilemap.draw(surface, offset, IN_FRONT)
        if self.game.debug["show_hitboxes"]:
            self._draw_hitboxes(surface, offset)
        self.hud.draw(surface, self.player.hp, self.fragments_collected, self.fragments_total)

    def _draw_hitboxes(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        def box(rect, color):
            pygame.draw.rect(surface, color, rect.move(-offset[0], -offset[1]), 1)

        box(self.player.rect, s.COLOR_GLITCH_GREEN)
        if sword := self.player.sword_rect():
            box(sword, s.COLOR_PIX_PLUME)
        for enemy in self.enemies:
            box(enemy.rect, s.COLOR_GLITCH_MAGENTA)
