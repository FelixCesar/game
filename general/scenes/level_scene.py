"""Escena genérica de nivel: carga un .tmx con Pix, enemigos, jefes, pickups, diálogos y salidas."""
from general.core.resources import map_path

import logging
import random

import pygame

import settings as s
from general.core import save
from general.core.camera import Camera
from general.core.timer import Timer
from general.entities.player import Player
from niveles._01_pradera.enemigos.slime import Slime
from niveles._06_bloc.enemigos.loose_letter import LooseLetter
from niveles._02_castillo.jefes.test_guardian import TestGuardian
from niveles._06_bloc.jefes.supressor import Supressor, InkBolt
from general.fx import glitch_fx
from general.fx.world_corruption import draw_background_corruption
from general.fx.particles import Particles
from general.fx.screen_shake import ScreenShake
from general.scenes.base_scene import Scene
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from general.scenes.death_scene import DeathScene
from general.scenes.dialog_scene import DialogScene
from general.scenes.pause_scene import PauseScene
from general.ui.hud import Hud
from general.world.level_loader import build_entities
from general.world.tilemap import BEHIND_PLAYER, IN_FRONT, Tilemap

log = logging.getLogger(__name__)

BANNER_TIME = s.NIVEL_AVISO_TIEMPO
BANNER_FONT = s.NIVEL_AVISO_FUENTE
GLITCH_COLORS = s.NIVEL_FALLO_COLORES
SLIME_COLORS = s.NIVEL_BABA_COLORES
DEATH_PARTICLES = s.NIVEL_MUERTE_PARTICULAS
CLIP_PARTICLES = s.NIVEL_CLIP_PARTICULAS
BOSS_PARTICLES = s.NIVEL_JEFE_PARTICULAS
TALK_REACH = s.NIVEL_CONVERSACION_ALCANCE
CARET_BLINK = s.NIVEL_CURSOR_TEXTO_PARPADEO
ERASED_ALPHA = s.NIVEL_BORRADO_OPACIDAD
HIT_COLORS = s.NIVEL_GOLPE_COLORES
LETTER_FEEDBACK_COUNT = s.NIVEL_LETRA_RESPUESTA_CANTIDAD
LETTER_FEEDBACK_SPEED = s.NIVEL_LETRA_RESPUESTA_VELOCIDAD
LETTER_FEEDBACK_LIFE = s.NIVEL_LETRA_RESPUESTA_PERSISTENCIA
LETTER_CORRECT_COLORS = s.NIVEL_LETRA_CORRECTA_COLORES
LETTER_ERROR_COLORS = s.NIVEL_LETRA_ERROR_COLORES


class LevelScene(Scene):
    BOSS_MUSIC = s.NIVEL_JEFE_MUSICA
    def __init__(self, game, level_id: str) -> None:
        super().__init__(game)
        self.level_id = level_id
        self.checkpoint: tuple[float, float] | None = None
        self.hud = Hud(game.assets)
        self.death_timer = Timer(s.MUERTE_ESPERA)
        self.rng = random.Random()
        self.shake = ScreenShake(self.rng)
        self.banner = Timer(BANNER_TIME)
        self.banner_text = ""
        self.banner_font = game.assets.font(None, BANNER_FONT)
        self._load()

    # --- Carga y reinicios ---

    def _load(self) -> None:
        """Recrea mapa y entidades; Pix aparece en el último checkpoint si lo hay."""
        self.notepad_art = None
        self.letter_defeats = []
        self.pradera_art = None
        self.castle_art = None
        self.tilemap = self._create_tilemap()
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
        from general.core.configuration import apply_player_tuning
        apply_player_tuning(self.player, self.level_id)
        for name in self.game.save["glitches"]:
            self.player.unlock(name)
        self.player.loose_pixels = s.NIVELES.get(self.level_id, {}).get("act", 1) >= 2
        for cp in self.checkpoints:
            cp.active = cp.respawn_point == self.checkpoint
        self.fragments_total = s.FRAGMENTOS_POR_NIVEL
        self.camera = Camera(self.tilemap.width, self.tilemap.height)
        self.camera.update(self.player.rect, 0, snap=True)
        self.particles = Particles(self.rng)
        self.slime_defeats: list[tuple[pygame.Rect, float, int]] = []
        self.guardian_defeats: list[tuple[pygame.Rect, float, int]] = []
        self.dying = False
        self.time = 0.0
        self.checkpoint_flash = None
        self.skip_frames = 0
        self.last_frame: pygame.Surface | None = None
        self._play_level_music()

    def _create_tilemap(self) -> Tilemap:
        return Tilemap.from_tmx(map_path(f'{self.level_id}.tmx'))

    def _play_level_music(self) -> None:
        music = s.NIVELES.get(self.level_id, {}).get("music")
        if music != self.game.audio.current_music:
            self.game.audio.stop_music()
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
        self._go(s.NIVELES.get(self.level_id, {}).get("next", "crash"))

    def _go(self, target: str) -> None:
        """Sale del nivel hacia otro nivel o hacia una escena especial."""
        # imports aquí: estas escenas importan a su vez LevelScene
        from general.scenes.credits_scene import CreditsScene
        from niveles._05_escritorio.escena import DesktopScene
        from general.scenes.levels import open_level

        if target in s.NIVELES:
            destination = open_level(self.game, target)
            if self.level_id == 'level1' and target == 'level2':
                from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene
                if CastleEntryScene.FLAG not in self.game.save['flags']:
                    destination = CastleEntryScene(self.game, destination)
            self.game.save["level"] = target
            save.write(self.game.save)
            self.game.scenes.replace(destination)
        elif target == "crash":
            frozen = pygame.Surface(self.game.presentation.get_size())
            if not self.draw_presentation(frozen):
                logical = pygame.Surface(self.game.surface.get_size())
                self.draw(logical)
                pygame.transform.scale(logical, frozen.get_size(), frozen)
            self.game.scenes.replace(CrashScene(self.game, frozen))
        elif target == "desktop":
            if self.level_id == 'notepad':
                from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
                if NotepadCinematicScene.EXIT_FLAG not in self.game.save['flags']:
                    self.game.scenes.push(NotepadCinematicScene(self.game, self, exiting=True))
                    return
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

        was_grounded, fall_speed = player.on_ground, player.vel.y
        player.update(dt, self.game.input, self.tilemap)
        self.game.audio.movement_feedback(player, was_grounded, fall_speed)
        self.particles.movement_feedback(
            player, was_grounded, fall_speed, dt, self.game.reduce_effects
        )
        if player.clipping and not was_clipping:
            self.particles.emit(player.rect.center, CLIP_PARTICLES, GLITCH_COLORS)
            self.game.audio.play_sfx("glitch_clip.wav")
        if player.stun.active and not was_stunned:
            self._shake(*s.SACUDIDA_ATURDIMIENTO)
        if player.stability.micro_error == "skip" and micro_before != "skip":
            self.skip_frames = s.MICRO_ERROR_OMITIR_FOTOGRAMAS

        if not player.dead and self.level_id == 'level2' and self._arena(introductions_only=True):
            return
        scene_before_combat = self.game.scenes.top
        self._combat(dt)
        if self.game.scenes.top is not scene_before_combat:
            return
        self._puzzles()
        if self.game.scenes.top is not scene_before_combat:
            return
        if self.level_id == 'notepad' and self.word_done:
            from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
            if NotepadCinematicScene.SAVE_FLAG not in self.game.save['flags']:
                self.game.scenes.push(NotepadCinematicScene(self.game, self, saved=True))
                return
        self._chase(dt)
        self._hazards()
        self._collect(dt)
        scene_before_triggers=self.game.scenes.top
        self._triggers()
        if self.game.scenes.top is not scene_before_triggers:
            return
        if self._arena():
            return
        self.camera.update(player.rect, dt)
        self.time += dt
        self.banner.update(dt)
        self.shake.update(dt)
        self.particles.update(dt)
        self.letter_defeats = [(rect, remaining - dt, glyph)
                               for rect, remaining, glyph in self.letter_defeats if remaining > dt]
        self.slime_defeats = [(rect, remaining - dt, facing)
                              for rect, remaining, facing in self.slime_defeats if remaining > dt]
        self.guardian_defeats = [(rect, remaining - dt, facing)
                                 for rect, remaining, facing in self.guardian_defeats if remaining > dt]

        if not player.dead:
            if self.game.input.pressed("interact") and (talker := self._talker_near()):
                from general.entities.npc import Npc
                from niveles._01_pradera.cinematicas.villager_scene import VillagerScene

                first_meeting = (self.level_id == "level1" and isinstance(talker, Npc)
                                 and talker.dialog_id == "lorem"
                                 and VillagerScene.FLAG not in self.game.save["flags"])
                if first_meeting:
                    if player.on_ground and player.state.value in ("idle", "run"):
                        self.game.scenes.push(VillagerScene(self.game, self, talker))
                else:
                    lines = self.game.assets.dialog(talker.dialog_id)
                    self.game.scenes.push(DialogScene(self.game, lines))
                return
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
        if amount <= 0:
            return
        if amount<=0:
            return
        if self.game.debug["infinite_life"]:
            return
        if self.player.take_damage(amount, source_x):
            self.particles.emit(self.player.rect.center, 1 if self.game.reduce_effects else 4,
                                HIT_COLORS, speed=32, life=.14)
            self.game.audio.play_sfx("hurt.wav")
            self._shake(*s.SACUDIDA_HERIDA)

    def _combat(self, dt: float) -> None:
        player = self.player
        sword = player.sword_rect()
        for enemy in self.enemies:
            arriving=isinstance(enemy,Supressor) and enemy.state=='arrival'
            enemy.update(dt, player, self.tilemap)
            if arriving and enemy.state=='land':
                self.game.audio.play_sfx('land.wav')
                self.particles.emit(enemy.rect.midbottom,2 if self.game.reduce_effects else 10,
                                    ('#B9A2C6','#6C458C','#EEE4D2'),speed=36,life=.3)
                self._shake(2,.16)
            self._block(enemy.blocker())
            hittable = sword and id(enemy) not in player.hit_ids and enemy.can_be_hit(player)
            if hittable and sword.colliderect(enemy.rect):
                player.hit_ids.add(id(enemy))
                health_before = enemy.hp
                enemy.take_hit(s.DANO_ESPADA)
                if enemy.hp < health_before:
                    self.particles.emit(sword.clip(enemy.rect).center,
                                        1 if self.game.reduce_effects else 4,
                                        HIT_COLORS, speed=38, life=.14)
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
                if self.level_id=='notepad' and key.order==len(self.letter_keys)-1 and self.bosses:
                    boss=self.bosses[0]
                    if boss.summon():self.game.audio.play_music('notepad_boss.wav')
                    self._show_banner('El Supresor protege la ultima R. Ataca cuando baje el borrador')
                    continue
                key.lit = True
                self.next_letter += 1
                self.game.audio.play_sfx("pickup.wav")
                if self.level_id == 'notepad':
                    self.particles.emit(key.rect.center, 1 if self.game.reduce_effects else LETTER_FEEDBACK_COUNT,
                                        LETTER_CORRECT_COLORS, speed=LETTER_FEEDBACK_SPEED,
                                        life=LETTER_FEEDBACK_LIFE)
                if self.next_letter == len(self.letter_keys):
                    self._word_solved()
                elif self.level_id == 'notepad':
                    following = next(k for k in self.letter_keys if k.order == self.next_letter)
                    self._show_banner(f"{self.next_letter}/{len(self.letter_keys)} correcto. Sigue: {following.letter}")
            else:  # letra equivocada: la palabra empieza de nuevo
                for k in self.letter_keys:
                    k.lit = False
                self.next_letter = 0
                self.game.audio.play_sfx("error.wav")
                self._shake(*s.SACUDIDA_HERIDA)
                if self.level_id == 'notepad':
                    self.particles.emit(key.rect.center, 1 if self.game.reduce_effects else LETTER_FEEDBACK_COUNT,
                                        LETTER_ERROR_COLORS, speed=LETTER_FEEDBACK_SPEED,
                                        life=LETTER_FEEDBACK_LIFE)
                    first = min(self.letter_keys, key=lambda key: key.order)
                    self._show_banner(f"Orden incorrecto. Empieza por {first.letter}")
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
        self._show_banner("Archivo guardado. Sal al escritorio" if self.level_id == 'notepad'
                          else "Archivo guardado")
        flag = f"{self.level_id}_done"
        if flag not in self.game.save["flags"]:
            self.game.save["flags"].append(flag)
        save.write(self.game.save)
        if self.level_id == 'notepad':
            self.game.audio.play_sfx("checkpoint.wav")

    def _chase(self, dt: float) -> None:
        """El Cursor de texto sube borrando las plataformas que deja atrás."""
        for chaser in self.chasers:
            chaser.update(dt)
            if chaser.y >= chaser.start_y:
                continue
            platforms = self.tilemap.layers.get("platforms")
            first_row = -(-int(chaser.y) // s.TAMANO_BALDOSA)  # techo de la división
            for row in range(first_row, self.tilemap.rows):
                platforms[row] = [None] * self.tilemap.cols
            player = self.player
            if player.rect.bottom > chaser.y and not player.dead:
                from niveles._06_bloc import config as bloc_cfg
                self._hurt(bloc_cfg.PERSEGUIDOR_DANO, player.rect.centerx)
                player.vel.y = s.FUERZA_SALTO  # lo escupe hacia arriba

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
        if isinstance(enemy, LooseLetter) and self.level_id == "notepad":
            self.letter_defeats.append((enemy.rect.copy(), LooseLetter.DEFEAT_TIME, enemy.glyph))
            return
        if isinstance(enemy, Slime) and self.level_id == "level1":
            self.slime_defeats.append((enemy.rect.copy(), s.BABA_DERROTA_TIEMPO, enemy.facing))
            self.particles.emit(enemy.rect.center, 1 if self.game.reduce_effects else 6,
                                SLIME_COLORS, speed=28, life=.2)
            return
        if enemy in self.bosses:
            if isinstance(enemy, TestGuardian):
                self.guardian_defeats.append((enemy.rect.copy(), s.GUARDIAN_DERROTA_TIEMPO, enemy.facing))
            self.bosses.remove(enemy)
            if isinstance(enemy,Supressor):
                enemy.spawned.clear()
                self.enemies=[item for item in self.enemies if not isinstance(item,InkBolt)]
            self.particles.emit(enemy.rect.center, BOSS_PARTICLES, GLITCH_COLORS, speed=140)
            self._show_banner(f"¡{enemy.NAME} derrotado!")
            self._play_level_music()
            if (isinstance(enemy, TestGuardian) and not enemy.alive and not self.player.dead
                    and self.game.scenes.top is self):
                from niveles._02_castillo.cinematicas.guardian_defeat_scene import GuardianDefeatScene
                if GuardianDefeatScene.FLAG not in self.game.save['flags']:
                    self.game.scenes.push(GuardianDefeatScene(self.game, self, enemy))
        else:
            self.particles.emit(enemy.rect.center, DEATH_PARTICLES, GLITCH_COLORS)

    def _arena(self, *, introductions_only: bool = False) -> bool:
        """Fija la cámara dentro de un `camera_lock` y despierta al jefe que esté en él."""
        player = self.player
        lock = next((r for r in self.camera_locks if r.contains(player.rect)), None)
        self.camera.bounds = lock or pygame.Rect(0, 0, self.tilemap.width, self.tilemap.height)
        for boss in self.bosses:
            if isinstance(boss,Supressor) and not boss.armed:continue
            if lock and not boss.active and lock.colliderect(boss.rect):
                if isinstance(boss, TestGuardian):
                    from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene
                    if GuardianIntroScene.FLAG not in self.game.save['flags']:
                        if not player.dead:
                            self.game.scenes.push(GuardianIntroScene(self.game, self, boss))
                            return True
                        continue
                if introductions_only:
                    continue
                boss.activate()
                if isinstance(boss, TestGuardian):
                    boss.slash_clock.start()
                self.game.audio.play_music(GuardianIntroScene.MUSIC if isinstance(boss, TestGuardian)
                                           else self.BOSS_MUSIC)
                if boss.intro_dialog and not isinstance(boss, TestGuardian):
                    lines = self.game.assets.dialog(boss.intro_dialog)
                    self.game.scenes.push(DialogScene(self.game, lines))
        return False

    def _talker_near(self):
        reach = self.player.rect.inflate(2 * TALK_REACH, 0)
        return next((t for t in self.talkers if t.rect.colliderect(reach)), None)

    def _show_banner(self, text: str) -> None:
        self.banner_text = text
        self.banner.start(s.JEFE_AVISO_TIEMPO)

    def _hazards(self) -> None:
        player = self.player
        for tile in self.tilemap.tiles_in("hazards", player.rect):
            self._hurt(s.PELIGRO_DANO, tile.centerx)
            break
        if player.rect.top > self.tilemap.height and not player.dead:
            if not self.game.debug["infinite_life"]:
                player.hp = max(0, player.hp - s.CAIDA_DANO)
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
                if self._checkpoint_heals(cp):player.heal()
                if not cp.active:
                    self._activate(cp)

    def _checkpoint_heals(self,checkpoint) -> bool:
        return True

    def _activate(self, checkpoint) -> None:
        for cp in self.checkpoints:
            cp.active = cp is checkpoint
        self.checkpoint = checkpoint.respawn_point
        self.player.spawn.update(self.checkpoint)
        self.checkpoint_flash = (checkpoint.rect.centerx,self.time)
        self.particles.emit(checkpoint.rect.center,1 if self.game.reduce_effects else 6,
                            ('#8FE2DE','#C6B8C9','#E7C889'),speed=18,life=.5)
        self._show_banner('Punto de reaparición activado')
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
            self._show_banner("Sube: el cursor borra el texto")
        elif event == "unlock_clip":
            first="clip" not in self.game.save["glitches"]
            if first:
                self.game.save["glitches"].append("clip")
            self.player.unlock("clip")
            if first:
                save.write(self.game.save)
                if self.level_id=='level2':
                    from niveles._02_castillo.cinematicas.clip_discovery_scene import ClipDiscoveryScene
                    self.game.scenes.push(ClipDiscoveryScene(self.game,self))
                else:
                    self.game.scenes.push(DialogScene(self.game,self.game.assets.dialog('unlock_clip')))
        else:
            log.info("Evento aún no soportado: %s", event)

    # --- Dibujo ---

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        if self.level_id == 'level1':
            from niveles._01_pradera.escena import draw_presentation
        elif self.level_id == 'level2':
            from niveles._02_castillo.escena import draw_presentation
        elif self.level_id == 'notepad':
            from niveles._06_bloc.escena import draw_presentation
        else:
            return False
        return draw_presentation(self, surface)

    def draw(self, surface: pygame.Surface) -> None:
        if self.skip_frames and self.last_frame and not self.game.reduce_effects:
            # micro-error: la pantalla "salta" repitiendo el último frame
            self.skip_frames -= 1
            surface.blit(self.last_frame, (0, 0))
            return
        self._draw_background(surface)
        sx, sy = self.shake.offset
        offset = (self.camera.offset[0] + sx, self.camera.offset[1] + sy)
        blink = int(self.time / s.FALLO_PARED_PARPADEO) % 2 == 1
        self.tilemap.draw(surface, offset, BEHIND_PLAYER, invert=("glitch_walls",) if blink else ())
        view = pygame.Rect(*offset, surface.get_width(), surface.get_height())
        self.particles.draw(
            surface, offset, self.tilemap.solids_in(view)
            + self.tilemap.tiles_in("platforms", view) + self.tilemap.tiles_in("hazards", view)
        )
        antenna = self._current_antenna()
        shown_antennas = [a for a in self.antennas if a.active or a is antenna]
        entities = (*self.talkers, *self.checkpoints, *self.pickups, *self.letter_keys)
        for entity in (*entities, *shown_antennas, *self.enemies):
            entity.draw(surface, offset)
        self._draw_chasers(surface, offset)
        if (talker := self._talker_near()) and not self.player.dead:
            # flecha "pulsa ↑" dibujada: la fuente por defecto no tiene el carácter
            x, y = talker.rect.centerx - offset[0], talker.rect.top - offset[1] - 3
            pygame.draw.polygon(surface, s.COLOR_PIX_PENACHO, [(x, y - 4), (x - 3, y), (x + 3, y)])
        self.player.draw(surface, offset)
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
            if boss.active and (not isinstance(boss,Supressor) or boss.armed):
                boss.draw_bar(surface, self.banner_font)
        if self.banner.active:
            text = self.banner_font.render(self.banner_text, False, s.COLOR_FALLO_VERDE)
            box = text.get_rect(center=(surface.get_width() // 2, 40)).inflate(8, 4)
            surface.fill(s.COLOR_CONTORNO, box)
            surface.blit(text, text.get_rect(center=box.center))
        self.last_frame = surface.copy()

    def _draw_background(self, surface: pygame.Surface) -> None:
        surface.fill(s.NIVELES.get(self.level_id, {}).get("bg", s.COLOR_CIELO))
        draw_background_corruption(
            surface, self.level_id, self.tilemap.width,
            pygame.Rect(*self.camera.offset, surface.get_width(), surface.get_height()),
            self.time, self.game.reduce_effects,
        )

    def _draw_chasers(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        for chaser in self.chasers:
            if chaser.y >= chaser.start_y:
                continue
            y = round(chaser.y) - offset[1]
            erased = pygame.Surface((surface.get_width(), max(0, surface.get_height() - y)))
            erased.fill(s.COLOR_VENTANA_BORDE)
            erased.set_alpha(ERASED_ALPHA)
            surface.blit(erased, (0, y))
            if int(self.time / CARET_BLINK) % 2 == 0:
                surface.fill(s.COLOR_TEXTO, (0, y - 1, surface.get_width(), 2))

    def _post_fx(self, surface: pygame.Surface) -> None:
        if self.game.reduce_effects:
            return
        if self.player.stability.unstable:
            glitch_fx.rgb_split(surface, s.RGB_SEPARACION_INESTABLE)
        if self.player.clipping:
            glitch_fx.line_shift(surface, s.CLIP_LINEA_DESPLAZAMIENTO, self.rng)
            glitch_fx.noise(surface, s.CLIP_RUIDO, self.rng)

    def _draw_hitboxes(self, surface: pygame.Surface, offset: tuple[int, int]) -> None:
        def box(rect, color):
            pygame.draw.rect(surface, color, rect.move(-offset[0], -offset[1]), 1)

        box(self.player.rect, s.COLOR_FALLO_VERDE)
        if sword := self.player.sword_rect():
            box(sword, s.COLOR_PIX_PENACHO)
        for enemy in self.enemies:
            box(enemy.rect, s.COLOR_FALLO_MAGENTA)
        for trigger in self.triggers:
            box(trigger.rect, s.COLOR_WINDOWS_AZUL)
