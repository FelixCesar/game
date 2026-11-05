"""Escena genérica de nivel: carga un .tmx con Pix, enemigos, jefes, pickups, diálogos y salidas."""

import logging
import random

import pygame

import settings as s
from src.core import save
from src.core.camera import Camera
from src.core.timer import Timer
from src.entities.player import Player
from src.fx import glitch_fx
from src.fx.particles import Particles
from src.fx.screen_shake import ScreenShake
from src.scenes.base_scene import Scene
from src.scenes.crash_scene import CrashScene
from src.scenes.death_scene import DeathScene
from src.scenes.dialog_scene import DialogScene
from src.scenes.pause_scene import PauseScene
from src.ui.hud import Hud
from src.world.level_loader import build_entities
from src.world.tilemap import BEHIND_PLAYER, IN_FRONT, Tilemap

log = logging.getLogger(__name__)

BANNER_TIME = 2.5
BANNER_FONT = 16
GLITCH_COLORS = (s.COLOR_GLITCH_MAGENTA, s.COLOR_GLITCH_CYAN, s.COLOR_GLITCH_GREEN)
DEATH_PARTICLES = 12
CLIP_PARTICLES = 16
BOSS_PARTICLES = 48
TALK_REACH = 6  # px extra a cada lado para poder hablar con un NPC o cartel
CARET_BLINK = 0.4
ERASED_ALPHA = 60  # la zona que ya borró el Cursor de texto se ve gris


class LevelScene(Scene):
    def __init__(self, game, level_id: str) -> None:
        super().__init__(game)
        self.level_id = level_id
        self.checkpoint: tuple[float, float] | None = None
        self.hud = Hud(game.assets)
        self.death_timer = Timer(s.DEATH_DELAY)
        self.rng = random.Random()
        self.shake = ScreenShake(self.rng)
        self.banner = Timer(BANNER_TIME)
        self.banner_text = ""
        self.banner_font = game.assets.font(None, BANNER_FONT)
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
        self.triggers = entities.triggers
        self.talkers = entities.talkers
        self.exits = entities.exits
        self.camera_locks = entities.camera_locks
        self.bosses = entities.bosses
        self.letter_keys = entities.letter_keys
        self.chasers = entities.chasers
        self.antennas = entities.antennas
        self.next_letter = 0
        self.word_done = not self.letter_keys  # niveles sin reto de palabra: salida libre
        self.player = Player(self.checkpoint or entities.spawn, self.game.assets)
        for name in self.game.save["glitches"]:
            self.player.unlock(name)
        self.player.loose_pixels = s.LEVELS.get(self.level_id, {}).get("act", 1) >= 2
        for cp in self.checkpoints:
            cp.active = cp.respawn_point == self.checkpoint
        self.fragments_total = s.FRAGMENTS_PER_LEVEL
        self.camera = Camera(self.tilemap.width, self.tilemap.height)
        self.camera.update(self.player.rect, 0, snap=True)
        self.particles = Particles(self.rng)
        self.dying = False
        self.time = 0.0
        self.skip_frames = 0
        self.last_frame: pygame.Surface | None = None
        self._play_level_music()

    def _play_level_music(self) -> None:
        music = s.LEVELS.get(self.level_id, {}).get("music")
        if music:
            self.game.audio.play_music(music)

    def retry(self) -> None:
        self._load()

    def restart(self) -> None:
        self.checkpoint = None
        self._load()

    def debug_reload(self) -> None:
        self._load()

    def debug_next_level(self) -> None:
        self._go(s.LEVELS.get(self.level_id, {}).get("next", "crash"))

    def _go(self, target: str) -> None:
        """Sale del nivel hacia otro nivel o hacia una escena especial."""
        # imports aquí: estas escenas importan a su vez LevelScene
        from src.scenes.credits_scene import CreditsScene
        from src.scenes.desktop_scene import DesktopScene
        from src.scenes.levels import open_level

        if target in s.LEVELS:
            self.game.save["level"] = target
            save.write(self.game.save)
            self.game.scenes.replace(open_level(self.game, target))
        elif target == "crash":
            frozen = self.last_frame or self.game.surface
            self.game.scenes.replace(CrashScene(self.game, frozen))
        elif target == "desktop":
            self.game.save["level"] = "desktop"
            save.write(self.game.save)
            self.game.scenes.replace(DesktopScene(self.game))
        elif target == "credits":
            self.game.scenes.replace(CreditsScene(self.game))
        else:
            log.warning("Salida a un destino desconocido: %s", target)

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
        player.god_mode = self.game.debug["infinite_life"]
        was_clipping, was_stunned = player.clipping, player.stun.active
        micro_before = player.stability.micro_error

        player.update(dt, self.game.input, self.tilemap)
        if player.clipping and not was_clipping:
            self.particles.emit(player.rect.center, CLIP_PARTICLES, GLITCH_COLORS)
            self.game.audio.play_sfx("glitch_clip.wav")
        if player.stun.active and not was_stunned:
            self._shake(*s.SHAKE_STUN)
        if player.stability.micro_error == "skip" and micro_before != "skip":
            self.skip_frames = s.MICRO_ERROR_SKIP_FRAMES

        self._combat(dt)
        self._puzzles()
        self._chase(dt)
        self._hazards()
        self._collect(dt)
        self._triggers()
        self._arena()
        self.camera.update(player.rect, dt)
        self.time += dt
        self.banner.update(dt)
        self.shake.update(dt)
        self.particles.update(dt)

        if not player.dead:
            if self.game.input.pressed("interact") and (talker := self._talker_near()):
                lines = self.game.assets.dialog(talker.dialog_id)
                self.game.scenes.push(DialogScene(self.game, lines))
            for exit_ in self.exits:
                if exit_.rect.colliderect(player.rect) and not self.bosses and self.word_done:
                    self._go(exit_.target)
                    return
        if player.dead:
            if not self.dying:
                self.dying = True
                self.death_timer.start()
            self.death_timer.update(dt)
            if not self.death_timer.active:
                self.game.scenes.push(DeathScene(self.game, self))

    def _shake(self, intensity: float, duration: float) -> None:
        if not self.game.reduce_effects:
            self.shake.start(intensity, duration)

    def _hurt(self, amount: int, source_x: float) -> None:
        if self.game.debug["infinite_life"]:
            return
        if self.player.take_damage(amount, source_x):
            self.game.audio.play_sfx("hurt.wav")
            self._shake(*s.SHAKE_HURT)

    def _combat(self, dt: float) -> None:
        player = self.player
        sword = player.sword_rect()
        for enemy in self.enemies:
            enemy.update(dt, player, self.tilemap)
            self._block(enemy.blocker())
            hittable = sword and id(enemy) not in player.hit_ids and enemy.can_be_hit(player)
            if hittable and sword.colliderect(enemy.rect):
                player.hit_ids.add(id(enemy))
                enemy.take_hit(s.SWORD_DAMAGE)
                self.game.audio.play_sfx("sword.wav")
            elif enemy.alive and enemy.rect.colliderect(player.rect):
                self._hurt(enemy.damage, enemy.rect.centerx)
            attack = enemy.attack_rect()
            if attack and attack.colliderect(player.rect):
                self._hurt(enemy.damage, enemy.rect.centerx)
        for enemy in self.enemies:
            if not enemy.alive:
                self._on_enemy_killed(enemy)
        spawned = [new for enemy in self.enemies for new in enemy.spawned]
        for enemy in self.enemies:
            enemy.spawned.clear()
        self.enemies = [e for e in self.enemies if e.alive] + spawned

    def _sword_hits(self, target) -> bool:
        """La espada toca `target` por primera vez en este tajo."""
        sword = self.player.sword_rect()
        if not sword or id(target) in self.player.hit_ids or not sword.colliderect(target.rect):
            return False
        self.player.hit_ids.add(id(target))
        return True

    def _puzzles(self) -> None:
        """Reto de letras (golpearlas en orden) y antenas del jefe Dinosaurio."""
        for key in self.letter_keys:
            if key.lit or not self._sword_hits(key):
                continue
            if key.order == self.next_letter:
                key.lit = True
                self.next_letter += 1
                self.game.audio.play_sfx("pickup.wav")
                if self.next_letter == len(self.letter_keys):
                    self._word_solved()
            else:  # letra equivocada: la palabra empieza de nuevo
                for k in self.letter_keys:
                    k.lit = False
                self.next_letter = 0
                self.game.audio.play_sfx("error.wav")
                self._shake(*s.SHAKE_HURT)
        antenna = self._current_antenna()
        if antenna and self._sword_hits(antenna):
            antenna.hits += 1
            self.game.audio.play_sfx("pickup.wav")
            if antenna.active:
                for boss in self.bosses:
                    boss.lose_signal()

    def _current_antenna(self):
        """La antena que toca activar ahora (aparecen de una en una)."""
        return next((a for a in self.antennas if not a.active), None)

    def _word_solved(self) -> None:
        self.word_done = True
        self._show_banner("Archivo guardado")
        flag = f"{self.level_id}_done"
        if flag not in self.game.save["flags"]:
            self.game.save["flags"].append(flag)
        save.write(self.game.save)

    def _chase(self, dt: float) -> None:
        """El Cursor de texto sube borrando las plataformas que deja atrás."""
        for chaser in self.chasers:
            chaser.update(dt)
            if chaser.y >= chaser.start_y:
                continue
            platforms = self.tilemap.layers.get("platforms")
            first_row = -(-int(chaser.y) // s.TILE_SIZE)  # techo de la división
            for row in range(first_row, self.tilemap.rows):
                platforms[row] = [None] * self.tilemap.cols
            player = self.player
            if player.rect.bottom > chaser.y and not player.dead:
                self._hurt(s.CHASER_DAMAGE, player.rect.centerx)
                player.vel.y = s.JUMP_VELOCITY  # lo escupe hacia arriba

    def _block(self, wall: pygame.Rect | None) -> None:
        """Saca a Pix de una zona sólida de un enemigo (escudo) salvo que use Clip."""
        player = self.player
        if not wall or player.clipping or not wall.colliderect(player.rect):
            return
        if player.rect.centerx < wall.centerx:
            player.rect.right = wall.left
        else:
            player.rect.left = wall.right
        player.pos.x = player.rect.x
        player.vel.x = 0

    def _on_enemy_killed(self, enemy) -> None:
        if enemy in self.bosses:
            self.bosses.remove(enemy)
            self.particles.emit(enemy.rect.center, BOSS_PARTICLES, GLITCH_COLORS, speed=140)
            self._show_banner(f"¡{enemy.NAME} derrotado!")
            self._play_level_music()
        else:
            self.particles.emit(enemy.rect.center, DEATH_PARTICLES, GLITCH_COLORS)

    def _arena(self) -> None:
        """Fija la cámara dentro de un `camera_lock` y despierta al jefe que esté en él."""
        player = self.player
        lock = next((r for r in self.camera_locks if r.contains(player.rect)), None)
        self.camera.bounds = lock or pygame.Rect(0, 0, self.tilemap.width, self.tilemap.height)
        for boss in self.bosses:
            if lock and not boss.active and lock.colliderect(boss.rect):
                boss.activate()
                self.game.audio.play_music("boss.ogg")
                if boss.intro_dialog:
                    lines = self.game.assets.dialog(boss.intro_dialog)
                    self.game.scenes.push(DialogScene(self.game, lines))

    def _talker_near(self):
        reach = self.player.rect.inflate(2 * TALK_REACH, 0)
        return next((t for t in self.talkers if t.rect.colliderect(reach)), None)

    def _show_banner(self, text: str) -> None:
        self.banner_text = text
        self.banner.start(s.BOSS_BANNER_TIME)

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

    def _triggers(self) -> None:
        for trigger in self.triggers:
            if not trigger.fired and trigger.rect.colliderect(self.player.rect):
                trigger.fired = True
                self._fire(trigger.event)

    def _fire(self, event: str) -> None:
        if event == "start_chase":
            for chaser in self.chasers:
                chaser.active = True
        elif event == "unlock_clip":
            if "clip" not in self.game.save["glitches"]:
                self.game.save["glitches"].append("clip")
            self.player.unlock("clip")
            self.game.scenes.push(DialogScene(self.game, self.game.assets.dialog("unlock_clip")))
        else:
            log.info("Evento aún no soportado: %s", event)

    # --- Dibujo ---

    def draw(self, surface: pygame.Surface) -> None:
        if self.skip_frames and self.last_frame and not self.game.reduce_effects:
            # micro-error: la pantalla "salta" repitiendo el último frame
            self.skip_frames -= 1
            surface.blit(self.last_frame, (0, 0))
            return
        self._draw_background(surface)
        sx, sy = self.shake.offset
        offset = (self.camera.offset[0] + sx, self.camera.offset[1] + sy)
        blink = int(self.time / s.GLITCH_WALL_BLINK) % 2 == 1
        self.tilemap.draw(surface, offset, BEHIND_PLAYER, invert=("glitch_walls",) if blink else ())
        antenna = self._current_antenna()
        shown_antennas = [a for a in self.antennas if a.active or a is antenna]
        entities = (*self.talkers, *self.checkpoints, *self.pickups, *self.letter_keys)
        for entity in (*entities, *shown_antennas, *self.enemies):
            entity.draw(surface, offset)
        self._draw_chasers(surface, offset)
        if (talker := self._talker_near()) and not self.player.dead:
            # flecha "pulsa ↑" dibujada: la fuente por defecto no tiene el carácter
            x, y = talker.rect.centerx - offset[0], talker.rect.top - offset[1] - 3
            pygame.draw.polygon(surface, s.COLOR_PIX_PLUME, [(x, y - 4), (x - 3, y), (x + 3, y)])
        self.player.draw(surface, offset)
        self.particles.draw(surface, offset)
        self.tilemap.draw(surface, offset, IN_FRONT)
        self._post_fx(surface)
        if self.game.debug["show_hitboxes"]:
            self._draw_hitboxes(surface, offset)
        player = self.player
        glitch = player.glitch
        self.hud.draw(
            surface,
            player.hp,
            self.fragments_collected,
            self.fragments_total,
            player.stability.value if glitch else None,
            glitch.label if glitch else None,
        )
        for boss in self.bosses:
            if boss.active:
                boss.draw_bar(surface, self.banner_font)
        if self.banner.active:
            text = self.banner_font.render(self.banner_text, False, s.COLOR_GLITCH_GREEN)
            box = text.get_rect(center=(surface.get_width() // 2, 40)).inflate(8, 4)
            surface.fill(s.COLOR_OUTLINE, box)
            surface.blit(text, text.get_rect(center=box.center))
        self.last_frame = surface.copy()

    def _draw_background(self, surface: pygame.Surface) -> None:
        surface.fill(s.LEVELS.get(self.level_id, {}).get("bg", s.COLOR_SKY))

    def _draw_chasers(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        for chaser in self.chasers:
            if chaser.y >= chaser.start_y:
                continue
            y = round(chaser.y) - offset[1]
            erased = pygame.Surface((surface.get_width(), max(0, surface.get_height() - y)))
            erased.fill(s.COLOR_WINDOW_BORDER)
            erased.set_alpha(ERASED_ALPHA)
            surface.blit(erased, (0, y))
            if int(self.time / CARET_BLINK) % 2 == 0:
                surface.fill(s.COLOR_TEXT, (0, y - 1, surface.get_width(), 2))

    def _post_fx(self, surface: pygame.Surface) -> None:
        if self.game.reduce_effects:
            return
        if self.player.stability.unstable:
            glitch_fx.rgb_split(surface, s.RGB_SPLIT_UNSTABLE)
        if self.player.clipping:
            glitch_fx.line_shift(surface, s.CLIP_LINE_SHIFT, self.rng)
            glitch_fx.noise(surface, s.CLIP_NOISE, self.rng)

    def _draw_hitboxes(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        def box(rect, color):
            pygame.draw.rect(surface, color, rect.move(-offset[0], -offset[1]), 1)

        box(self.player.rect, s.COLOR_GLITCH_GREEN)
        if sword := self.player.sword_rect():
            box(sword, s.COLOR_PIX_PLUME)
        for enemy in self.enemies:
            box(enemy.rect, s.COLOR_GLITCH_MAGENTA)
        for trigger in self.triggers:
            box(trigger.rect, s.COLOR_WIN_BLUE)
