"""Presentación de Pradera a resolución de ventana, independiente de la física."""
from niveles._01_pradera import config as cfg

from math import pi, sin
from typing import TYPE_CHECKING

import pygame

import settings as s
from general.core.assets import Assets
from general.entities.character_art import animation_frames, character_frame
from general.fx.world_corruption import (
    corruption_at, draw_background_corruption, draw_broken_decoration,
)
from general.world.tilemap import Tilemap
from niveles._01_pradera.arte.pradera_terrain import PraderaTerrain
from niveles._01_pradera.arte.pradera_talkers import TalkerArt
from general.entities.npc import Npc
from niveles._01_pradera.enemigos.slime import Slime
from niveles._01_pradera.arte.pradera_slime import SlimeArt
from niveles._01_pradera.enemigos.bat import Bat
from niveles._01_pradera.arte.pradera_bat import BatArt
from general.world.spike_art import SpikeArt
from general.world.checkpoint_art import draw_checkpoint, draw_exit_sign

if TYPE_CHECKING:
    from general.scenes.level_scene import LevelScene


VIEW_SIZE = cfg.PRADERA_ARTE_VISTA_TAMANO
PLAYER_HEIGHT = cfg.PRADERA_ARTE_JUGADOR_ALTO
PROTECTION_ALPHA = cfg.PRADERA_ARTE_PROTECCION_OPACIDAD
BACKGROUND_OVERSCAN = cfg.PRADERA_ARTE_FONDO_SOBRANTE
SCENERY_FLOOR = 14 * s.TAMANO_BALDOSA


class PraderaArt:
    def __init__(self, assets: Assets, tilemap: Tilemap, character: str = "hombre") -> None:
        self.character = character
        self.background = assets.image("art/pradera/fondo_v1.png").convert()
        self.terrain = PraderaTerrain(assets)
        self.spikes = SpikeArt(assets)
        self.talker_art = TalkerArt(assets)
        self.slime_art = SlimeArt(assets)
        self.bat_art = BatArt(assets)
        decoration = assets.image("art/pradera/decoracion_fuente_v1.png")
        # La caja completa del árbol incluye el inicio del helecho vecino en la hoja fuente.
        self.tree = pygame.Surface((780, 880), pygame.SRCALPHA)
        self.tree.blit(decoration, (0, 0), (20, 20, 780, 600))
        self.tree.blit(decoration, (0, 600), (20, 620, 700, 280))
        self.ruin = decoration.subsurface((815, 195, 395, 325)).copy()
        self.wall = decoration.subsurface((1260, 240, 390, 285)).copy()
        self.ruin.set_alpha(195)
        self.wall.set_alpha(195)
        self.fern = decoration.subsurface((760, 680, 250, 170))
        self.flowers = decoration.subsurface((1070, 680, 250, 170))
        self.moss = decoration.subsurface((1370, 680, 300, 170))
        self.animations = {
            state: animation_frames(assets, character, state)
            for state in (
                "idle", "run", "jump", "fall", "dash", "attack", "attack2", "attack3",
                "hurt", "death", "glitch"
            )
        }
        self.blocks = self._blocks(tilemap)
        self.decorations = self._scenery_layout()
        self.scaled: dict[tuple, pygame.Surface] = {}
        self.last_size: tuple[int, int] | None = None

    @staticmethod
    def draw_wind(surface, image, dest, time, seed, reduced):
        """Mueve la copa en bandas pequeñas; la raíz y la fuente permanecen intactas."""
        if reduced:
            surface.blit(image,dest)
            return
        canopy = round(image.get_height()*.65)
        for i in range(5):
            top,bottom = round(i*canopy/5),round((i+1)*canopy/5)
            if bottom<=top:continue
            drift = round(sin(time*1.4+seed*.03)*(1-i/5)*max(1,dest.h*.012))
            surface.blit(image.subsurface((0,top,image.get_width(),bottom-top)),(dest.x+drift,dest.y+top))
        surface.blit(image.subsurface((0,canopy,image.get_width(),image.get_height()-canopy)),(dest.x,dest.y+canopy))

    def _scenery_layout(self) -> list[tuple[str, pygame.Rect]]:
        planned = (
            ("tree", -28, 110), ("tree", 350, 90), ("tree", 920, 100),
            ("tree", 1335, 98), ("tree", 1818, 100),
            ("ruin", 92, 30), ("wall", 432, 28), ("ruin", 1130, 25),
            ("ruin", 1410, 30), ("wall", 1580, 25),
            ("fern", 165, 9), ("fern", 650, 8), ("fern", 1030, 10), ("fern", 1510, 8),
            ("flowers", 235, 6), ("flowers", 730, 7), ("flowers", 1220, 6),
            ("flowers", 1480, 6), ("flowers", 1860, 6),
            ("moss", 285, 7), ("moss", 790, 6), ("moss", 1285, 7), ("moss", 1545, 6),
        )
        result = []
        for name, x, height in planned:
            image = getattr(self, name)
            width = round(height * image.get_width() / image.get_height())
            half = max(2, min(24, round(width * .32)))
            desired = x + width / 2
            candidates = [rect for kind, rect in self.blocks
                          if kind == "earth" and rect.w >= half * 2]
            if not candidates:
                continue
            def anchor(rect):
                return max(rect.left + half, min(desired, rect.right - half))
            ground = min(candidates, key=lambda rect: (
                abs(anchor(rect) - desired) + abs(rect.top - SCENERY_FLOOR)
            ))
            center = round(anchor(ground))
            if abs(center - desired) > 48:
                continue
            rect = pygame.Rect(center - width // 2, ground.top - height, width, height)
            result.append((name, rect))
        return sorted(result, key=lambda item: -item[1].h)

    def _draw_distant_background(
        self, surface: pygame.Surface, view: pygame.Rect, world_width: int, reduce_effects: bool
    ) -> None:
        size = (round(surface.get_width() * BACKGROUND_OVERSCAN),
                round(surface.get_height() * BACKGROUND_OVERSCAN))
        progress = 0 if reduce_effects else max(0, min(1, view.x / max(1, world_width - view.w)))
        x = -round((size[0] - surface.get_width()) * progress)
        y = -round((size[1] - surface.get_height()) / 2)
        surface.blit(self._scale(self.background, size), (x, y))

    @staticmethod
    def _blocks(tilemap: Tilemap) -> list[tuple[str, pygame.Rect]]:
        """Agrupa celdas ocupadas sin modificar mapa ni colisiones."""
        result = []
        for layer in ("solid", "platforms"):
            grid = tilemap.layers.get(layer, [])
            kinds = {}
            for y, row in enumerate(grid):
                for x, image in enumerate(row):
                    if not isinstance(image, pygame.Surface):
                        continue
                    center = image.get_at((image.get_width() // 2, image.get_height() // 2))
                    kind = "wood" if layer == "platforms" or center.a == 0 else "earth"
                    if center[:3] == s.COLOR_PIEDRA:
                        kind = "stone"
                    kinds[x, y] = kind
            while kinds:
                x, y = min(kinds, key=lambda point: (point[1], point[0]))
                kind = kinds[x, y]
                width = 1
                while kinds.get((x + width, y)) == kind:
                    width += 1
                height = 1
                while all(kinds.get((xx, y + height)) == kind for xx in range(x, x + width)):
                    height += 1
                for yy in range(y, y + height):
                    for xx in range(x, x + width):
                        del kinds[xx, yy]
                result.append((kind, pygame.Rect(x * s.TAMANO_BALDOSA, y * s.TAMANO_BALDOSA,
                                                width * s.TAMANO_BALDOSA, height * s.TAMANO_BALDOSA)))
        return result

    def _scale(self, image: pygame.Surface, size: tuple[int, int]) -> pygame.Surface:
        key = (image, size)
        if key not in self.scaled:
            self.scaled[key] = pygame.transform.scale(image, size)
        return self.scaled[key]

    @staticmethod
    def _overlay(surface: pygame.Surface, layer: pygame.Surface) -> None:
        """Escala solo los píxeles ocupados para evitar procesar pantallas transparentes."""
        bounds = layer.get_bounding_rect()
        if not bounds:
            return
        sx = surface.get_width() / layer.get_width()
        sy = surface.get_height() / layer.get_height()
        size = (round(bounds.w * sx), round(bounds.h * sy))
        surface.blit(pygame.transform.scale(layer.subsurface(bounds), size),
                     (round(bounds.x * sx), round(bounds.y * sy)))

    def _player_frame(self, level: "LevelScene") -> tuple[pygame.Surface, int, int]:
        return character_frame(
            self.animations, level.player, level.game.reduce_effects,
            level.death_timer if level.dying else None,
        )

    @staticmethod
    def _player_alpha(level: "LevelScene") -> int:
        player = level.player
        if player.dead:
            return 0 if level.dying and not level.death_timer.active else 255
        if not player.invincible.active:
            return 255
        if level.game.reduce_effects:
            return PROTECTION_ALPHA
        return 0 if int(player.invincible.remaining / s.PARPADEO_INTERVALO) % 2 else 255

    @staticmethod
    def _draw_sword_arc(
        surface: pygame.Surface, rect: pygame.Rect, facing: int, scale: float
    ) -> None:
        center_angle = 0 if facing > 0 else pi
        pygame.draw.arc(surface, "#FFF1C1", rect.inflate(-2, -2), center_angle - pi / 2,
                        center_angle + pi / 2, max(1, round(scale)))

    @staticmethod
    def _draw_clip_effect(surface, image, position, level, scale) -> None:
        player = level.player
        if not player.clipping or player.dead:
            return
        mask = pygame.mask.from_surface(image)
        outline = mask.to_surface(setcolor=s.COLOR_FALLO_CIAN, unsetcolor=(0, 0, 0, 0))
        width = max(1, round(scale / 3))
        for dx, dy in ((-width, 0), (width, 0), (0, -width), (0, width)):
            surface.blit(outline, (position[0] + dx, position[1] + dy))
        if not level.game.reduce_effects:
            trail = mask.to_surface(setcolor=s.COLOR_FALLO_MAGENTA, unsetcolor=(0, 0, 0, 0))
            trail.set_alpha(80)
            surface.blit(trail, (position[0] - round(4 * scale) * player.facing, position[1]))

    @staticmethod
    def _draw_dash_trail(surface, image, position, level, scale) -> None:
        player = level.player
        if not player.dash.active or player.state.value != "dash" or level.game.reduce_effects:
            return
        for distance, alpha in ((8, 28), (4, 56)):
            ghost = image.copy()
            ghost.set_alpha(alpha)
            surface.blit(ghost, (position[0] - round(distance * scale) * player.facing,
                                 position[1]))

    def draw(
        self, surface: pygame.Surface, level: "LevelScene", *,
        view: pygame.Rect | None = None, cinematic: bool = False, npc_pose: int | None = None,
    ) -> None:
        """Dibuja fuentes originales directamente al tamaño final, sin canvas 32 × 32."""
        if self.last_size != surface.get_size():
            self.scaled.clear()
            self.last_size = surface.get_size()
        view_size = view.size if view is not None else VIEW_SIZE
        scale = surface.get_width() / view_size[0]
        player = level.player
        ox = round(max(0, min(
            player.rect.centerx - VIEW_SIZE[0] / 2, level.tilemap.width - VIEW_SIZE[0]
        )))
        oy = round(max(0, min(
            player.rect.centery - VIEW_SIZE[1] / 2, level.tilemap.height - VIEW_SIZE[1]
        )))
        sx, sy = level.shake.offset
        offset = view.topleft if view is not None else (ox + sx, oy + sy)
        view = pygame.Rect(*offset, *view_size)

        def screen(rect):
            return pygame.Rect(
                round((rect.x - offset[0]) * scale), round((rect.y - offset[1]) * scale),
                round(rect.w * scale), round(rect.h * scale),
            )

        self._draw_distant_background(surface, view, level.tilemap.width, level.game.reduce_effects)
        draw_background_corruption(
            surface, level.level_id, level.tilemap.width, view, level.time, level.game.reduce_effects
        )
        for name, rect in self.decorations:
            image = getattr(self, name)
            if rect.colliderect(view):
                dest = screen(rect)
                if name in ('tree','fern','flowers') and corruption_at(level.level_id,rect.x,level.tilemap.width)<.1:
                    self.draw_wind(surface,self._scale(image,dest.size),dest,level.time,rect.x,level.game.reduce_effects)
                    continue
                draw_broken_decoration(
                    surface, self._scale(image, dest.size), dest,
                    corruption_at(level.level_id, rect.x, level.tilemap.width), rect.x,
                    level.time, level.game.reduce_effects,
                )
        for kind, rect in self.blocks:
            if not rect.colliderect(view):
                continue
            self.terrain.draw(surface, kind, screen(rect), scale)

        layer = pygame.Surface(view_size, pygame.SRCALPHA)
        level.particles.draw(
            layer, offset,
            level.tilemap.solids_in(view) + level.tilemap.tiles_in("platforms", view),
        )
        level.tilemap.draw(layer, offset, ("glitch_walls",))
        for tile in level.tilemap.tiles_in("hazards", view):
            self.spikes.draw(surface, screen(tile))
        for entity in (*level.pickups, *level.enemies):
            if not isinstance(entity, (Slime, Bat)):
                entity.draw(layer, offset)
        if level.game.debug["show_hitboxes"]:
            level._draw_hitboxes(layer, offset)
        self._overlay(surface, layer)
        if not cinematic:
            for checkpoint in level.checkpoints:
                if checkpoint.rect.inflate(40,40).colliderect(view):
                    draw_checkpoint(surface,screen(checkpoint.rect),checkpoint,level,scale)
            for exit_ in level.exits:
                if exit_.rect.inflate(40,40).colliderect(view):
                    draw_exit_sign(surface,screen(exit_.rect),level.game.assets,scale,'Hacia el castillo',level.word_done and not level.bosses)
        nearby = level._talker_near() if not player.dead else None
        prompt_body = None
        for talker in level.talkers:
            if not talker.rect.inflate(8, 8).colliderect(view):
                continue
            body = self.talker_art.draw(
                surface, talker, offset, scale, talker is nearby, player.rect.centerx,
                npc_pose if isinstance(talker, Npc) else None,
            )
            if talker is nearby:
                prompt_body = body

        for rect, remaining, facing in level.slime_defeats:
            if rect.inflate(6, 4).colliderect(view):
                self.slime_art.draw_defeat(surface, rect, remaining, facing, offset, scale)
        for enemy in level.enemies:
            if isinstance(enemy, Slime) and enemy.rect.inflate(6, 4).colliderect(view):
                self.slime_art.draw(surface, enemy, offset, scale, level.time)
            elif isinstance(enemy, Bat) and enemy.rect.inflate(12, 12).colliderect(view):
                self.bat_art.draw(surface, enemy, offset, scale, player.dead)

        alpha = self._player_alpha(level)
        if alpha:
            image, pivot, reference_height = self._player_frame(level)
            ratio = PLAYER_HEIGHT * scale / reference_height
            size = (
                max(1, round(image.get_width() * ratio)), max(1, round(image.get_height() * ratio))
            )
            image = self._scale(image, size)
            pivot = round(pivot * ratio)
            if player.facing < 0:
                image = pygame.transform.flip(image, True, False)
                pivot = image.get_width() - pivot
            if alpha < 255:
                image = image.copy()
                image.set_alpha(alpha)
            x = round((player.rect.centerx - offset[0]) * scale) - pivot
            y = round((player.rect.bottom - offset[1]) * scale) - image.get_height()
            self._draw_clip_effect(surface, image, (x, y), level, scale)
            self._draw_dash_trail(surface, image, (x, y), level, scale)
            surface.blit(image, (x, y))
        if sword := player.sword_rect():
            rect = screen(sword)
            self._draw_sword_arc(surface, rect, player.facing, scale)

        level._post_fx(surface)
        if not cinematic and prompt_body is not None and level.game.scenes.top in (None, level):
            label = "Hablar" if isinstance(nearby, Npc) else "Leer"
            self.talker_art.draw_prompt(surface, prompt_body, label, scale)

        if cinematic:
            return
        ui = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO), pygame.SRCALPHA)
        glitch = player.glitch
        ui.fill((*s.COLOR_CONTORNO, 220), (0, 0, 140 if glitch else 90, 28))
        ui.fill((*s.COLOR_CONTORNO, 220), (s.ANCHO_INTERNO - 54, 0, 54, 16))
        level.hud.draw(ui, player.hp, level.fragments_collected, level.fragments_total,
                       player.stability.value if glitch else None, glitch.label if glitch else None)
        self._overlay(surface, ui)
