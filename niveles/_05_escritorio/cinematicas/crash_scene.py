"""Ruptura desde los ojos de Pix, caída subjetiva y recepción de Cursor."""
from niveles._05_escritorio import config as cfg

import random
from math import exp, sin

import pygame

import settings as s
from general.core import save
from general.core.timer import Timer
from general.entities.character_art import animation_frames, draw_character
from general.fx.screen_shake import ScreenShake
from general.fx.particles import Particles, DUST_COLORS
from general.fx.digital_corruption import draw_signal_patch
from general.fx.transitions import Shatter
from general.fx.pixelfx_wipe import PixelFXWipe
from general.meta.fourth_wall import WindowShaker, desktop_background, get_username
from general.scenes.base_scene import Scene
from niveles._05_escritorio.escena import FLOOR_ROW, SPAWN, DesktopScene, draw_taskbar
from general.ui.pov_arms import PovArms
from niveles._05_escritorio.arte.cursor_art import CursorArt

T = s.TAMANO_BALDOSA
LAND_TIME = cfg.RUPTURA_ESCENA_ATERRIZAJE_TIEMPO
WINDOW_TIME = cfg.RUPTURA_ESCENA_VENTANA_TIEMPO
RECEPTION_TIME = cfg.RUPTURA_ESCENA_RECEPCION_TIEMPO
FONT_SIZE = cfg.RUPTURA_ESCENA_FUENTE_TAMANO


class CrashScene(Scene):
    FX_START = cfg.RUPTURA_ESCENA_EFECTOS_INICIO
    SOUNDS = ('crash.wav', 'error.wav', 'shatter.wav', 'intro_grab.wav', 'land.wav')
    CONTACT_SOURCES = ('art/cinematicas/pix_grip_ledge_v1.png',
                       'art/cinematicas/pix_slip_ledge_v1.png',
                       'art/cinematicas/cursor_rescue_pov_v1.png',
                       'art/cinematicas/pix_grip_strain_v1.png',
                       'art/cinematicas/cursor_reach_pov_v1.png')

    def __init__(self, game, frozen: pygame.Surface) -> None:
        super().__init__(game)
        self.frozen = frozen.copy()
        self.rng = random.Random()
        self.step = "freeze"
        self.finished = False
        self.timer = Timer(cfg.RUPTURA_CONGELACION_TIEMPO)
        self.timer.start()
        self.font = game.assets.font(None, FONT_SIZE)
        self.skip_font = game.assets.font(None, 14)
        self.hands = PovArms(game.assets)
        self.cursor = CursorArt(game.assets)
        self.contacts = tuple(game.assets.image(path) for path in self.CONTACT_SOURCES)
        self.contact_cache = {}
        self.rotation_cache = {}
        self.world = game.assets.image('art/cinematicas/guardian_arena_pov_v1.png')
        self.scaled = {}
        self.background = desktop_background(game, game.presentation.get_size())
        self.shaker = WindowShaker(self.rng)
        self.camera_shake = ScreenShake(self.rng)
        self.shatter: Shatter | None = None
        self.pix = game.assets.image("sprites/pix_fall.png").subsurface((0, 0, T, T))
        self.character = game.save["character"]
        self.fall_frames = animation_frames(game.assets, self.character, "fall")
        self.idle_frames = animation_frames(game.assets, self.character, "idle")
        self.land_frames = animation_frames(game.assets, self.character, "hurt")
        self.pix_pos = pygame.Vector2(SPAWN[0] - 3, -T)
        self.ejected = False
        self.caught = False
        self.catch_time = 0.0
        self.rupture_fx = None if game.reduce_effects else PixelFXWipe(game.assets)
        self.fx_time = None
        self.pix_vel = 0.0
        self.landing_particles = Particles(self.rng)
        name = get_username() if game.option("fourth_wall") else ""
        self.hello = f"¿Hola, {name}?" if name else "¿Hola?"

    def on_enter(self) -> None:
        self.game.audio.stop_music()
        self.game.audio.play_sfx("crash.wav")

    def on_exit(self) -> None:
        self.shaker.stop()
        self.camera_shake.timer.stop()

    def update(self, dt: float) -> None:
        if self.game.input.pressed("pause"):
            self._finish()
            return
        self.timer.update(dt)
        if self.fx_time is not None:
            self.fx_time += dt
        if self.caught:
            self.catch_time += dt
        self.shaker.update(dt)
        self.camera_shake.update(dt)
        self.landing_particles.update(dt)
        if self.step == "freeze" and not self.timer.active:
            self.step = "window"
            self.timer.start(WINDOW_TIME)
            self.game.audio.play_sfx("error.wav")
        elif self.step == "window" and (self.game.input.pressed("confirm") or not self.timer.active):
            self._break_screen()
        elif self.step == "shatter":
            if self.shatter is not None:
                self.shatter.update(dt)
            if self.timer.remaining <= (0 if self.game.reduce_effects else cfg.RUPTURA_FRAGMENTACION_TIEMPO - .5):
                self.ejected = True
                self.step = "fall"
        elif self.step == "fall":
            self._fall(dt)
        elif self.step == "land":
            if not self.timer.active:
                self.step = "hello"
                self.timer.start(RECEPTION_TIME)
        elif self.step == "hello":
            if not self.timer.active or self.game.input.pressed("confirm"):
                self._finish()

    def _fall(self, dt):
        floor = FLOOR_ROW * T - T
        if not self.caught and self.pix_pos.y >= floor * .38:
            self.caught = True
            self.catch_time = 0.0
            self.game.audio.play_sfx('intro_grab.wav')
        acceleration = -s.GRAVEDAD * .7 if self.caught else s.GRAVEDAD
        self.pix_vel = max(70 if self.caught else 0,
                           min(self.pix_vel + acceleration * dt, s.VELOCIDAD_CAIDA_MAXIMA))
        self.pix_pos.y += self.pix_vel * dt
        if self.shatter is not None and not self.shatter.done:
            self.shatter.update(dt)
        if self.pix_pos.y >= floor:
            self.pix_pos.y = floor
            self.pix_vel = 0.0
            self.step = "land"
            self.timer.start(LAND_TIME)
            self.game.audio.play_sfx("land.wav")
            if not self.game.reduce_effects:
                for x in (self.pix_pos.x - 1, self.pix_pos.x + T + 1):
                    self.landing_particles.emit((x, FLOOR_ROW * T - 1), 2, DUST_COLORS,
                                                speed=24, life=LAND_TIME, upward=True)

    def _break_screen(self) -> None:
        """La fractura atraviesa el suelo; confirmar permite adelantarla."""
        self.fx_time = max(0, WINDOW_TIME - self.timer.remaining - self.FX_START)
        self.step = "shatter"
        self.timer.start(.35 if self.game.reduce_effects else cfg.RUPTURA_FRAGMENTACION_TIEMPO)
        self.game.audio.play_sfx("shatter.wav")
        if self.game.reduce_effects:
            return
        broken = pygame.Surface(self.frozen.get_size(), pygame.SRCALPHA)
        self._pov_world(broken, 1, desktop=False)
        self.shatter = Shatter(broken, self.rng, grid=cfg.FRAGMENTACION_RUPTURA)

    def _finish(self) -> None:
        if self.finished:
            return
        self.finished = True
        self.game.save["level"] = "desktop"
        save.write(self.game.save)
        desktop = DesktopScene(self.game, self.background)
        desktop.player.rect.midbottom = (round(self.pix_pos.x + T / 2), FLOOR_ROW * T)
        desktop.player.pos.update(desktop.player.rect.topleft)
        desktop.cursor_pos.update(self.pix_pos.x + T / 2 - 48, FLOOR_ROW * T - 46)
        self.game.scenes.replace(desktop)

    def _pov_world(self, surface, rupture=0, *, desktop=True):
        size = surface.get_size()
        if size not in self.scaled:
            if len(self.scaled) >= 2:
                self.scaled.clear()
            self.scaled[size] = pygame.transform.scale(self.world, size).convert()
        if desktop:
            self._desktop_view(surface, rupture)
        else:
            surface.fill((0, 0, 0, 0))
        world = self.scaled[size]
        scale = size[0] / 480
        if rupture > 0:
            shifted = pygame.Surface(size, pygame.SRCALPHA)
            shifted.fill('#101729')
            shifted.blit(world, (0, round(28 * rupture * scale)))
            world = shifted
            depth = 30 + 132 * rupture
            points = ((184, 270), (209, 243), (218, 270 - depth), (239, 270 - depth + 17),
                      (257, 270 - depth - 9), (268, 233), (302, 270))
            polygon = [(round(x * scale), round(y * scale)) for x, y in points]
            pygame.draw.polygon(world, (0, 0, 0, 0), polygon)
            pygame.draw.lines(world, '#63ECED', False, polygon[1:-1], max(1, round(scale)))
        surface.blit(world, (0, 0))
        if rupture > 0:
            phase = 0 if self.game.reduce_effects else int(rupture * 9)
            for rect in ((177, 221, 32, 4), (280, 241, 36, 3), (330, 100, 8, 30)):
                patch = pygame.Rect(*(round(value * scale) for value in rect))
                draw_signal_patch(surface, patch, 12, phase, 160)

    def _caption(self, surface, text, *, y=252):
        scale = surface.get_width() / 480
        font = self.game.assets.font(None, max(1, round(14 * scale)))
        image = font.render(text, False, '#FFF1CC')
        box = image.get_rect(center=(surface.get_width() // 2, round(y * scale))).inflate(12 * scale, 6 * scale)
        surface.fill('#080E1B', box)
        surface.blit(image, image.get_rect(center=box.center))

    def _draw_rupture_fx(self, surface):
        if self.game.reduce_effects or self.rupture_fx is None:
            return
        at = WINDOW_TIME - self.timer.remaining - self.FX_START if self.step == 'window' else self.fx_time
        if at is None:
            return
        clip = surface.get_clip()
        scale = surface.get_width() / s.ANCHO_INTERNO
        surface.set_clip(clip.clip((0, 0, surface.get_width(), round(FLOOR_ROW * T * scale))))
        try:
            self.rupture_fx.draw(surface, at)
        finally:
            surface.set_clip(clip)

    def _hands(self, surface, reaching=False):
        progress = max(0, min(1, (WINDOW_TIME - self.timer.remaining) / WINDOW_TIME)) if self.step == 'window' else 1
        angle = 0 if self.game.reduce_effects else progress
        roots = ((.025, 1.16), (.98, 1.07))
        angles = (-4 - 15 * angle if reaching else -4, -3 + 13 * angle if reaching else -3)
        if self.step == 'fall' and not self.game.reduce_effects:
            progress = max(0, min(1, (self.pix_pos.y + T) / (FLOOR_ROW * T)))
            lift = 4 * progress * (1 - progress)
            roots = ((.025, 1.16 - .08 * lift), (.98, 1.07 + .04 * progress))
            angles = (-19 + 12 * progress, 10 - 14 * progress)
        self.hands.draw(surface, 0, 0, True, bottom=.94,
                        roots=roots, angles=angles)

    def _draw_cursor(self, surface, height, feet, pose=0):
        scale = surface.get_width() / 480
        frame = self.cursor.frames[0 if self.game.reduce_effects else pose]
        draw_character(surface, (frame, frame.get_width() // 2, 450),
                       (feet[0] * scale, feet[1] * scale), height * scale)

    def _contact_pose(self):
        elapsed = WINDOW_TIME - self.timer.remaining
        if elapsed < 1.65:
            return 0
        if elapsed < 2.2:
            return 3
        return 1 if elapsed < 3.1 else None

    def _contact(self, surface, index, *, ratio=1, offset=(0, 0), angle=0, pivot=None):
        angle = round(angle * 4) / 4
        size = surface.get_size()
        target = (round(size[0] * ratio), round(size[1] * ratio))
        key = index, target
        if key not in self.contact_cache:
            if len(self.contact_cache) >= 10:
                self.contact_cache.clear()
            image = pygame.transform.scale(self.contacts[index], target)
            bounds = image.get_bounding_rect(min_alpha=1)
            self.contact_cache[key] = (image.subsurface(bounds), bounds.topleft)
        scale = size[0] / 480
        image, crop = self.contact_cache[key]
        position = pygame.Vector2(round(offset[0] * scale) + crop[0], round(offset[1] * scale) + crop[1])
        if angle and pivot is not None:
            anchor = pygame.Vector2((offset[0] + pivot[0] * ratio) * scale,
                                    (offset[1] + pivot[1] * ratio) * scale)
            center = anchor + (position + pygame.Vector2(image.get_rect().center) - anchor).rotate(-angle)
            rotated = self._rotated(image, key, angle)
            surface.blit(rotated, rotated.get_rect(center=(round(center.x), round(center.y))))
        else:
            surface.blit(image, position)

    def _free_hand(self, surface):
        image = self.hands.arms[0]
        scale = surface.get_width() / 480
        progress = 0 if self.game.reduce_effects else max(0, min(1, self.pix_pos.y / 240))
        draw_character(surface, (image, 0, image.get_height()),
                       (0, (292 + 10 * progress) * scale), 220 * scale)

    def _ledge_debris(self, surface):
        progress = max(0, (WINDOW_TIME - self.timer.remaining - 3.1) / 1.1)
        if self.game.reduce_effects:
            return
        ratio = surface.get_width() / self.contacts[0].get_width() * 1.15
        scale = surface.get_width() / 480
        for index, rect in enumerate(((150, 320, 260, 270), (940, 320, 390, 300))):
            piece = self.contacts[0].subsurface(rect)
            piece = pygame.transform.scale(piece, (round(rect[2] * ratio), round(rect[3] * ratio)))
            piece = pygame.transform.rotate(piece, (1 if index else -1) * 25 * progress)
            center = ((rect[0] + rect[2] / 2) * ratio - 50 * scale,
                      (rect[1] + rect[3] / 2) * ratio + 120 * progress * progress * scale)
            surface.blit(piece, piece.get_rect(center=center))

    def _rescue(self, surface):
        # Mano y muñeca comparten capa: el contacto no se separa al frenar.
        angle = 0 if self.game.reduce_effects else -3.5 * exp(-5 * self.catch_time) * sin(12 * self.catch_time)
        if self.step == 'land' and not self.game.reduce_effects:
            angle += 1.2 * sin((LAND_TIME - self.timer.remaining) / LAND_TIME * 3.14159)
        self._contact(surface, 2, ratio=.7, offset=(0, 81), angle=angle,
                      pivot=(550 / 1672 * 480, 570 / 941 * 270))

    def _wrist_insert(self, surface):
        key = 'wrist', surface.get_size()
        if key not in self.contact_cache:
            self.contact_cache[key] = pygame.transform.scale(
                self.contacts[2].subsurface((380, 450, 620, 350)), surface.get_size())
        image = self.contact_cache[key]
        tilt = 0 if self.game.reduce_effects else round(-10 * exp(-5 * self.catch_time) * sin(12 * self.catch_time)) / 4
        image = self._rotated(image, key, tilt)
        surface.blit(image, image.get_rect(center=surface.get_rect().center))

    def _rotated(self, image, key, angle):
        if not angle:
            return image
        rotated_key = key, angle
        if rotated_key not in self.rotation_cache:
            if len(self.rotation_cache) >= 40:
                self.rotation_cache.clear()
            self.rotation_cache[rotated_key] = pygame.transform.rotate(image, angle)
        return self.rotation_cache[rotated_key]

    def _desktop_view(self, surface, depth=0):
        scale = surface.get_width() / 480
        shift = 0 if self.game.reduce_effects else round(-8 * depth * scale)
        surface.fill('#080E1B')
        surface.blit(pygame.transform.scale(self.background, surface.get_size()), (0, shift))

    def draw(self, surface, **kwargs):
        self.draw_presentation(surface)

    def draw_presentation(self, surface):
        scale = surface.get_width() / 480
        if self.step == 'freeze':
            elapsed = cfg.RUPTURA_CONGELACION_TIEMPO - self.timer.remaining
            if elapsed < .35:
                surface.blit(pygame.transform.scale(self.frozen, surface.get_size()), (0, 0))
            else:
                self._pov_world(surface)
                self._hands(surface)
                self._caption(surface, 'Pix: El suelo...')
        elif self.step == 'window':
            progress = max(0, min(1, (WINDOW_TIME - self.timer.remaining) / WINDOW_TIME))
            self._pov_world(surface, .6 if self.game.reduce_effects else progress)
            self._draw_rupture_fx(surface)
            pose = self._contact_pose()
            if pose is not None:
                elapsed = WINDOW_TIME - self.timer.remaining
                angle = 0 if self.game.reduce_effects else .35 * sin(elapsed * 8)
                self._contact(surface, pose, ratio=1.15, offset=(-50, 0), angle=angle,
                              pivot=(650 / 1672 * 480, 335 / 941 * 270))
                self._caption(surface, 'Pix: ¡Se está soltando!' if pose == 1 else 'Pix: Aguanta...')
            else:
                self._ledge_debris(surface)
                self._free_hand(surface)
                self._caption(surface, 'Pix: ¡No!')
        else:
            depth = 1 if self.step == 'shatter' else max(0, 1 - (self.pix_pos.y + T) / (FLOOR_ROW * T)) if self.step == 'fall' else 0
            self._desktop_view(surface, depth)
            ui = pygame.Surface((480, 270), pygame.SRCALPHA)
            draw_taskbar(ui, self.font)
            surface.blit(pygame.transform.scale(ui, surface.get_size()), (0, 0))
            if self.step == 'shatter':
                if self.shatter is not None:
                    self.shatter.draw(surface)
                elif self.timer.remaining > .17:
                    self._pov_world(surface, 1)
                self._draw_rupture_fx(surface)
                self._free_hand(surface)
            elif self.step == 'fall':
                if self.shatter is not None and not self.shatter.done:
                    self.shatter.draw(surface)
                self._draw_rupture_fx(surface)
                if self.caught:
                    if self.catch_time < .28:
                        self._wrist_insert(surface)
                    else:
                        self._rescue(surface)
                    self._caption(surface, 'Cursor: ¡Te tengo! No te sueltes.')
                else:
                    progress = max(0, min(1, self.pix_pos.y / (240 * .38)))
                    if self.game.reduce_effects:
                        progress = 1
                    if progress >= .45:
                        self._contact(surface, 4, ratio=.7, offset=(0, 81))
                    else:
                        self._free_hand(surface)
                        approach = min(1, progress / .45)
                        approach = approach * approach * (3 - 2 * approach)
                        self._draw_cursor(surface, 42 + 78 * approach, (500 - 238 * approach, 230), 2)
                    self._caption(surface, 'Cursor: ¡Dame la mano!')
            elif self.step == 'land':
                self._rescue(surface)
            elif self.step == 'hello':
                elapsed = RECEPTION_TIME - self.timer.remaining
                if elapsed < 3.8:
                    self._rescue(surface)
                    self._caption(surface, 'Cursor: Despacio. Ya estás a salvo.' if elapsed < 2 else
                                  'Pix: ¿Tú... puedes hablar?')
                else:
                    image, pivot = self.idle_frames[0][0]
                    draw_character(surface, (image, pivot, self.idle_frames[1]),
                                   ((self.pix_pos.x + T / 2) * scale, FLOOR_ROW * T * scale), 18 * scale)
                    self._draw_cursor(surface, 24, (self.pix_pos.x + T / 2 - 33, FLOOR_ROW * T - 13), 3)
                    self._caption(surface, 'Cursor: Me llaman Cursor. Sígueme.', y=54)
        self._draw_skip_hint(surface)
        return True

    def _draw_skip_hint(self, surface):
        scale = surface.get_width() / 480
        font = self.game.assets.font(None, max(1, round(8 * scale)))
        image = font.render('Esc / Start: omitir', False, '#FFF1CC')
        box = image.get_rect(topright=(surface.get_width() - 6 * scale, 6 * scale)).inflate(6 * scale, 4 * scale)
        surface.fill('#080E1B', box)
        surface.blit(image, image.get_rect(center=box.center))
