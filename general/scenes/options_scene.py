"""Opciones de accesibilidad y cuarta pared (Sí/No). Se guardan en save.json al cambiarlas."""

import pygame

import settings as s
from general.core import save
from general.scenes.base_scene import Scene
from general.ui.menus import Menu
from general.ui.loading_art import LoadingArt

FONT_SIZE = s.OPCIONES_ESCENA_FUENTE_TAMANO
BACK = "Volver"
TOGGLES = (
    ("Reducir efectos", "reduce_effects"),
    ("Cuarta pared", "fourth_wall"),
    ("Captura del escritorio", "desktop_capture"),
)
VOLUMES = (("Música", "music_volume"), ("Efectos", "sfx_volume"))
VOLUME_STEP = s.OPCIONES_ESCENA_VOLUMEN_PASO
HELP = (
    ('MENOS MOVIMIENTO', 'Reduce parpadeos', 'y movimiento.', '', 'Conserva las reglas', 'y la dificultad.'),
    ('CUARTA PARED', 'Activa guiños al', 'sistema y al nombre', 'de usuario.', '', 'Conserva tu progreso.'),
    ('FONDO DEL ESCRITORIO', 'Activado: captura', 'la pantalla completa.', '', 'Desactivado: usa', 'tu fondo de pantalla.'),
    ('MÚSICA', 'Ajusta los temas', 'del juego.', '', 'Izq. / der.: ajustar', '0% silencia la música.'),
    ('EFECTOS', 'Ajusta acciones,', 'avisos y navegación.', '', 'Izq. / der.: ajustar', '0% silencia efectos.'),
    ('VOLVER', 'Regresa a la', 'pantalla anterior.', '', 'Enter / A: aceptar', 'Esc / Start: volver'),
)


class OptionsScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.font = game.assets.font(None, FONT_SIZE)
        self.menu = Menu(self._labels(), self.font)
        self.art = LoadingArt(game.assets)
        self.backdrop = game.assets.image(LoadingArt.BACKGROUND)
        if min(self.backdrop.get_size()) <= 100:
            self.backdrop = None
        self.time = 0.0
        self.notice = ''
        self.save_error = False

    def _save_options(self) -> None:
        self.save_error = not save.write(self.game.save)
        self.notice = ('No se pudo guardar. El cambio sigue activo.' if self.save_error
                       else 'Cambios guardados')

    def _labels(self) -> tuple[str, ...]:
        toggles = (f"{label}: {'Sí' if self.game.option(key) else 'No'}" for label, key in TOGGLES)
        volumes = (f"{label}: {round(getattr(self.game.audio, key) * 100)}%"
                   for label, key in VOLUMES)
        return (*toggles, *volumes, BACK)

    def update(self, dt: float) -> None:
        if not self.game.reduce_effects:
            self.time += max(0, dt)
        if self.game.input.pressed("pause"):
            self.game.audio.play_sfx("ui_back.wav")
            self.game.scenes.pop()
            return
        volume_index = self.menu.index - len(TOGGLES)
        delta = int(self.game.input.pressed("right")) - int(self.game.input.pressed("left"))
        if delta and 0 <= volume_index < len(VOLUMES):
            _, key = VOLUMES[volume_index]
            value = max(0, min(1, round(getattr(self.game.audio, key) + delta * VOLUME_STEP, 1)))
            setattr(self.game.audio, key, value)
            self.game.save["options"][key] = value
            if key == "music_volume" and self.game.audio.enabled:
                pygame.mixer.music.set_volume(value)
            self._save_options()
            self.menu.options = self._labels()
            self.game.audio.play_sfx("ui_move.wav")
        previous = self.menu.index
        choice = self.menu.update(self.game.input)
        if previous != self.menu.index:
            self.game.audio.play_sfx("ui_move.wav")
        if choice == BACK:
            self.game.audio.play_sfx("ui_back.wav")
            self.game.scenes.pop()
        elif choice and self.menu.index < len(TOGGLES):
            key = TOGGLES[self.menu.index][1]
            self.game.save["options"][key] = not self.game.option(key)
            self._save_options()
            self.menu.options = self._labels()
            self.game.audio.play_sfx("ui_confirm.wav")

    def draw(self, surface: pygame.Surface) -> None:
        self.draw_presentation(surface)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        scale = surface.get_width() / s.ANCHO_INTERNO
        self.art.draw_world(surface, self.backdrop, self.time, self.game.reduce_effects)

        def label(text, x, y, size, color=LoadingArt.PAPER):
            font = self.game.assets.font(None, max(1, round(size * scale)))
            surface.blit(font.render(text, False, color), (round(x * scale), round(y * scale)))

        label('NULL / OPCIONES', 30, 24, 10, '#AFC9D7')
        label('TU EXPERIENCIA', 30, 43, 30)
        panel = pygame.Surface((round(280 * scale), round(143 * scale)), pygame.SRCALPHA)
        panel.fill((5, 15, 28, 210))
        surface.blit(panel, (round(30 * scale), round(78 * scale)))
        for index, text in enumerate(self.menu.options):
            y = 82 + index * 23
            selected = index == self.menu.index
            if selected:
                box = pygame.Rect(round(30 * scale), round((y - 3) * scale),
                                  round(280 * scale), round(22 * scale))
                surface.fill('#102536', box)
                surface.fill(LoadingArt.CYAN, (box.x, box.y, max(1, round(2 * scale)), box.h))
            label(text, 40, y, 18, LoadingArt.PAPER if selected else '#B5C9D6')
            volume_index = index - len(TOGGLES)
            if 0 <= volume_index < len(VOLUMES):
                value = getattr(self.game.audio, VOLUMES[volume_index][1])
                bar = pygame.Rect(round(211 * scale), round((y + 6) * scale),
                                  round(83 * scale), max(1, round(5 * scale)))
                surface.fill('#385265', bar)
                fill = bar.copy()
                fill.w = round(bar.w * max(0, min(1, value)))
                surface.fill(LoadingArt.CYAN, fill)
        help_panel = pygame.Surface((round(132 * scale), round(143 * scale)), pygame.SRCALPHA)
        help_panel.fill((5, 15, 28, 225))
        surface.blit(help_panel, (round(320 * scale), round(78 * scale)))
        for row, text in enumerate(HELP[self.menu.index]):
            label(text, 328, 88 + row * 17, 10 if row == 0 else 12,
                  LoadingArt.CYAN if row == 0 else '#CBDDE6')
        if self.notice:
            label(self.notice, 30, 224, 11, LoadingArt.PINK if self.save_error else '#87E7C7')
        label('Arriba / abajo: elegir    Izq. / der.: volumen', 30, 239, 10, '#B5C9D6')
        action = ('Izq. / der.: ajustar' if len(TOGGLES) <= self.menu.index < len(TOGGLES) + len(VOLUMES)
                  else 'Enter / A: volver' if self.menu.index == len(self.menu.options) - 1
                  else 'Enter / A: cambiar')
        label(f'{action}    Esc / Start: volver', 30, 254, 9, '#AFC9D7')
        return True
