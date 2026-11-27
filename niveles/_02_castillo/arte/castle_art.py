"""Presentación del Castillo a resolución final; conserva el mapa y la física."""

import pygame
from typing import TYPE_CHECKING

import settings as s
from general.core.assets import Assets
from general.entities.character_art import CHARACTER_STATES, animation_frames, character_frame
from general.entities.npc import Npc
from general.fx.world_corruption import draw_background_corruption
from niveles._01_pradera.arte.pradera_art import PraderaArt, VIEW_SIZE, PLAYER_HEIGHT
from niveles._01_pradera.arte.pradera_talkers import TalkerArt
from niveles._02_castillo.arte.castle_enemies import CastleEnemiesArt
from niveles._02_castillo.enemigos.missing_guard import MissingGuard
from niveles._02_castillo.enemigos.torch import Torch
from niveles._02_castillo.jefes.test_guardian import TestGuardian
from niveles._02_castillo.arte.guardian_art import GuardianArt
from general.world.spike_art import SpikeArt
from general.world.checkpoint_art import draw_checkpoint, draw_exit_sign
from general.world.act1_scenery import Act1Scenery

if TYPE_CHECKING:
    from general.scenes.level_scene import LevelScene


class CastleArt:
    def __init__(self, assets: Assets, character: str = "hombre") -> None:
        self.background = assets.image("art/castillo/fondo_v1.png")
        source = assets.image("art/castillo/terreno_fuente_v1.png")
        if min(self.background.get_size()) < 256 or source.get_size() != (2172, 724):
            raise ValueError("Arte de Castillo incompatible")
        self.pieces = {
            "solid": source.subsurface((116, 107, 513, 513)),
            "platforms": source.subsurface((799, 313, 575, 133)),
            "glitch_walls": source.subsurface((1544, 107, 513, 513)),
        }
        self.animations = {state: animation_frames(assets, character, state)
                           for state in CHARACTER_STATES}
        self.talkers = TalkerArt(assets)
        self.enemies = CastleEnemiesArt(assets)
        self.guardian = GuardianArt(assets)
        self.spikes = SpikeArt(assets)
        self.scenery = Act1Scenery(assets)
        self.scaled = {}
        self.last_size = None

    def _scale(self, image, size):
        key = (image, size)
        if key not in self.scaled:
            self.scaled[key] = pygame.transform.scale(image, size)
        return self.scaled[key]

    def draw_tile(self, surface: pygame.Surface, kind: str, rect: pygame.Rect) -> None:
        dest = rect.copy()
        if kind == "platforms":
            dest.h = max(1, round(rect.h / 4))
        surface.blit(self._scale(self.pieces[kind], dest.size), dest)

    def draw(self, surface: pygame.Surface, level: "LevelScene", *, cinematic: bool = False) -> None:
        if self.last_size != surface.get_size():
            self.scaled.clear()
            self.last_size = surface.get_size()
        player = level.player
        bounds = level.camera.bounds
        ox = max(bounds.left, min(player.rect.centerx - VIEW_SIZE[0] // 2,
                                  max(bounds.left, bounds.right - VIEW_SIZE[0])))
        oy = max(bounds.top, min(player.rect.centery - VIEW_SIZE[1] // 2,
                                 max(bounds.top, bounds.bottom - VIEW_SIZE[1])))
        sx, sy = level.shake.offset
        offset = (ox + sx, oy + sy)
        view = pygame.Rect(*offset, *VIEW_SIZE)
        scale = surface.get_width() / VIEW_SIZE[0]
        def screen(rect):
            return pygame.Rect(round((rect.x - offset[0]) * scale),
                               round((rect.y - offset[1]) * scale),
                               round(rect.w * scale), round(rect.h * scale))

        surface.blit(self._scale(self.background, surface.get_size()), (0, 0))
        draw_background_corruption(surface, level.level_id, level.tilemap.width, view,
                                   level.time, level.game.reduce_effects)
        self.scenery.draw(surface,'missing',offset,level.tilemap.width,level.time,
                          level.game.reduce_effects,view_width=VIEW_SIZE[0],ceiling=100)
        for kind in ("solid", "platforms", "glitch_walls"):
            for tile in level.tilemap.tiles_in(kind, view):
                self.draw_tile(surface, kind, screen(tile))
        layer = pygame.Surface(VIEW_SIZE, pygame.SRCALPHA)
        level.particles.draw(layer, offset, level.tilemap.solids_in(view)
                             + level.tilemap.tiles_in("platforms", view))
        for tile in level.tilemap.tiles_in("hazards", view):
            self.spikes.draw(surface, screen(tile))
        for entity in (*level.pickups, *level.enemies):
            if not isinstance(entity, (MissingGuard, Torch, TestGuardian)):
                entity.draw(layer, offset)
        if level.game.debug["show_hitboxes"]:
            level._draw_hitboxes(layer, offset)
        PraderaArt._overlay(surface, layer)
        if not cinematic:
            for checkpoint in level.checkpoints:
                if checkpoint.rect.inflate(40,40).colliderect(view):
                    draw_checkpoint(surface,screen(checkpoint.rect),checkpoint,level,scale)
            for exit_ in level.exits:
                if exit_.rect.inflate(40,40).colliderect(view):
                    draw_exit_sign(surface,screen(exit_.rect),level.game.assets,scale,
                                   'Hacia la mazmorra' if not level.bosses else 'Derrota al guardián',
                                   not level.bosses and level.word_done)
        for rect, remaining, facing in level.guardian_defeats:
            self.guardian.draw_defeat(surface, rect, remaining, facing, offset, scale)
        for enemy in level.enemies:
            if isinstance(enemy, TestGuardian):
                self.guardian.draw(surface, enemy, player, offset, scale, level.time,
                                   level.game.reduce_effects)
            if isinstance(enemy, (MissingGuard, Torch)) and enemy.rect.inflate(20, 20).colliderect(view):
                if not enemy.flash.active or level.game.reduce_effects:
                    self.enemies.draw(surface, enemy, player, offset, scale, level.game.reduce_effects)
        nearby = level._talker_near() if not player.dead else None
        prompt = None
        for talker in level.talkers:
            if talker.rect.inflate(8, 8).colliderect(view):
                body = self.talkers.draw(surface, talker, offset, scale,
                                         talker is nearby, player.rect.centerx)
                if talker is nearby:
                    prompt = body
        alpha = PraderaArt._player_alpha(level)
        if alpha:
            image, pivot, reference = character_frame(
                self.animations, player, level.game.reduce_effects,
                level.death_timer if level.dying else None,
            )
            ratio = PLAYER_HEIGHT * scale / reference
            image = self._scale(image, (max(1, round(image.get_width() * ratio)),
                                        max(1, round(image.get_height() * ratio))))
            pivot = round(pivot * ratio)
            if player.facing < 0:
                image = pygame.transform.flip(image, True, False)
                pivot = image.get_width() - pivot
            if alpha < 255:
                image = image.copy()
                image.set_alpha(alpha)
            pos = (round((player.rect.centerx - offset[0]) * scale) - pivot,
                   round((player.rect.bottom - offset[1]) * scale) - image.get_height())
            PraderaArt._draw_clip_effect(surface, image, pos, level, scale)
            PraderaArt._draw_dash_trail(surface, image, pos, level, scale)
            surface.blit(image, pos)
        if sword := player.sword_rect():
            PraderaArt._draw_sword_arc(surface, screen(sword), player.facing, scale)
        foreground = pygame.Surface(VIEW_SIZE, pygame.SRCALPHA)
        level.tilemap.draw(foreground, offset, ("foreground",))
        PraderaArt._overlay(surface, foreground)
        level._post_fx(surface)
        if cinematic:
            return
        if prompt is not None and level.game.scenes.top in (None, level):
            label = "Hablar" if isinstance(nearby, Npc) else "Leer"
            self.talkers.draw_prompt(surface, prompt, label, scale)
        ui = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO), pygame.SRCALPHA)
        glitch = player.glitch
        ui.fill((*s.COLOR_CONTORNO, 220), (0, 0, 140 if glitch else 90, 28))
        level.hud.draw(ui, player.hp, level.fragments_collected, level.fragments_total,
                       player.stability.value if glitch else None, glitch.label if glitch else None)
        for boss in level.bosses:
            if boss.active:
                boss.draw_bar(ui, level.banner_font)
        if level.banner.active:
            text = level.banner_font.render(level.banner_text, False, s.COLOR_FALLO_VERDE)
            box = text.get_rect(center=(s.ANCHO_INTERNO // 2, 40)).inflate(8, 4)
            ui.fill(s.COLOR_CONTORNO, box)
            ui.blit(text, text.get_rect(center=box.center))
        PraderaArt._overlay(surface, ui)
