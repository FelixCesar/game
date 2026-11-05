"""Crash de Crown Quest (NIVELES.md):
1. la imagen se congela con errores crecientes; 2. ventana "dejó de funcionar";
3. la ventana del juego tiembla y la pantalla cae en pedazos; 4. Pix cae sobre la barra de
tareas del escritorio; 5. "¿Hola, {usuario}?" → DesktopScene.
"""

import random

import pygame

import settings as s
from src.core import save
from src.core.timer import Timer
from src.fx import glitch_fx
from src.fx.screen_shake import ScreenShake
from src.fx.transitions import Shatter
from src.meta.fourth_wall import WindowShaker, desktop_background, get_username
from src.scenes.base_scene import Scene
from src.scenes.desktop_scene import FLOOR_ROW, SPAWN, DesktopScene, draw_taskbar
from src.ui.fake_window import FONT_SIZE, FakeWindow

T = s.TILE_SIZE
HELLO_FONT = 20
WINDOW_LINES = ["Crown Quest.exe ha dejado de funcionar.", "Windows está buscando una solución..."]


class CrashScene(Scene):
    def __init__(self, game, frozen: pygame.Surface) -> None:
        super().__init__(game)
        self.frozen = frozen.copy()
        self.rng = random.Random()
        self.step = "freeze"
        self.timer = Timer(s.CRASH_FREEZE_TIME)
        self.timer.start()
        self.font = game.assets.font(None, FONT_SIZE)
        self.hello_font = game.assets.font(None, HELLO_FONT)
        self.window = FakeWindow(self.font, "Crown Quest", WINDOW_LINES, ("Cerrar", "Esperar"))
        self.background = desktop_background(game)
        self.shaker = WindowShaker(self.rng)
        self.camera_shake = ScreenShake(self.rng)
        self.shatter: Shatter | None = None
        self.pix = game.assets.image("sprites/pix_fall.png").subsurface((0, 0, T, T))
        self.pix_pos = pygame.Vector2(SPAWN[0] - 3, -T)
        self.pix_vel = 0.0
        name = get_username() if game.option("fourth_wall") else ""
        self.hello = f"¿Hola, {name}?" if name else "¿Hola?"

    def on_enter(self) -> None:
        self.game.audio.stop_music()
        self.game.audio.play_sfx("crash.wav")

    def _glitch_amount(self) -> float:
        """0 → 1 durante el congelado; se queda en 1 después."""
        if self.step != "freeze":
            return 1.0
        return 1 - self.timer.remaining / s.CRASH_FREEZE_TIME

    def update(self, dt: float) -> None:
        self.timer.update(dt)
        self.shaker.update(dt)
        self.camera_shake.update(dt)
        if self.step == "freeze" and not self.timer.active:
            self.step = "window"
            self.game.audio.play_sfx("error.wav")
        elif self.step == "window" and self.window.update(self.game.input):
            self._break_screen()
        elif self.step == "shatter":
            self.shatter.update(dt)
            if self.shatter.done or not self.timer.active:
                self.step = "fall"
        elif self.step == "fall":
            self.pix_vel = min(self.pix_vel + s.GRAVITY * dt, s.MAX_FALL_SPEED)
            self.pix_pos.y += self.pix_vel * dt
            floor = FLOOR_ROW * T - T
            if self.pix_pos.y >= floor:
                self.pix_pos.y = floor
                self.step = "hello"
                self.timer.start(s.CRASH_HELLO_TIME)
        elif self.step == "hello":
            if not self.timer.active or self.game.input.pressed("confirm"):
                self._finish()

    def _break_screen(self) -> None:
        """Cualquiera de los dos botones sigue la secuencia."""
        self.step = "shatter"
        self.timer.start(s.CRASH_SHATTER_TIME)
        broken = self.frozen.copy()
        self._apply_glitch(broken)
        self.shatter = Shatter(broken, self.rng)
        if self.game.reduce_effects:
            return
        if self.game.option("fourth_wall") and self.shaker.available:
            self.shaker.start(*s.WINDOW_SHAKE)
        else:
            self.camera_shake.start(*s.WINDOW_SHAKE)

    def _finish(self) -> None:
        self.game.save["level"] = "desktop"
        save.write(self.game.save)
        self.game.scenes.replace(DesktopScene(self.game, self.background))

    def _apply_glitch(self, surface: pygame.Surface) -> None:
        if self.game.reduce_effects:
            return
        amount = self._glitch_amount()
        glitch_fx.rgb_split(surface, round(s.CRASH_GLITCH_MAX * amount))
        glitch_fx.line_shift(surface, round(6 * amount), self.rng, bands=round(8 * amount))
        glitch_fx.noise(surface, 0.04 * amount, self.rng)

    def draw(self, surface: pygame.Surface) -> None:
        if self.step in ("freeze", "window"):
            surface.blit(self.frozen, (0, 0))
            self._apply_glitch(surface)
            if self.step == "window":
                self.window.draw(surface, surface.get_rect().center)
            return
        dx, dy = self.camera_shake.offset
        surface.blit(self.background, (dx, dy))
        draw_taskbar(surface, self.font)
        if self.step == "shatter":
            self.shatter.draw(surface)
            return
        surface.blit(self.pix, self.pix_pos)
        if self.step == "hello":
            text = self.hello_font.render(self.hello, False, (255, 255, 255))
            box = text.get_rect(center=(surface.get_width() // 2, 90)).inflate(16, 10)
            surface.fill(s.COLOR_OUTLINE, box)
            pygame.draw.rect(surface, (255, 255, 255), box, 1)
            surface.blit(text, text.get_rect(center=box.center))
