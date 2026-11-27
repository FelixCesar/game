"""Prólogo por planos de acción; el mundo jugable espera sin avanzar."""
from niveles._00_inicio import config as cfg
import pygame
import settings as s
from general.fx.digital_corruption import draw_signal_patch
from general.scenes.base_scene import Scene
from general.entities.character_art import animation_frames, draw_character
from niveles._00_inicio.arte.prologue_actor import PrologueActor
from general.ui.loading_art import LoadingArt

DURATION = cfg.PROLOGO_ESCENA_DURACION
ROOM_SOURCE = 'art/cinematicas/habitacion_fuente_v1.png'
MOUSE_SOURCE = 'art/cinematicas/raton_detalle_v1.png'
CURSOR_SOURCE = 'art/cinematicas/cursor_duda_v1.png'
ACTION_SOURCES = (ROOM_SOURCE, MOUSE_SOURCE, CURSOR_SOURCE, *PrologueActor.SOURCES)
EMPTY_ROOM = cfg.PROLOGO_ESCENA_VACIA_HABITACION
SCREEN = pygame.Rect(146, 64, 188, 97)
CUES = cfg.PROLOGO_ESCENA_SENALES

class OpeningScene(Scene):
    def __init__(self, game, level, character=None):
        super().__init__(game)
        self.level = level
        self.time = 0.0
        self.room = game.assets.image(ROOM_SOURCE)
        self.mouse = game.assets.image(MOUSE_SOURCE)
        self.actor = PrologueActor(game.assets)
        self.void = game.assets.image(LoadingArt.BACKGROUND)
        source = game.assets.image(CURSOR_SOURCE)
        self.cursor_frames = []
        self.cursor_tips = []
        self.cursor_height = 1
        if source.get_width() > 100:
            for index in range(4):
                cell = source.subsurface((index*source.get_width()//4, 0, source.get_width()//4, source.get_height()))
                bounds = cell.get_bounding_rect(min_alpha=200)
                bodies = pygame.mask.from_surface(cell, 200).connected_components(32)
                body = max(bodies, key=lambda mask: mask.count()).get_bounding_rects()[0] if bodies else bounds
                self.cursor_frames.append(cell.subsurface(bounds))
                self.cursor_tips.append((body.x-bounds.x, body.y-bounds.y))
                self.cursor_height = max(self.cursor_height, body.height)
        self.fall_frames = animation_frames(game.assets, character or game.save['character'], 'fall')
        self.landscape = game.assets.image('art/pradera/fondo_v1.png')
        self.backgrounds = {}
        self.void_backgrounds = {}
        self.channels = []
        self.ambience = None

    def _play(self, name, loops=0):
        sound = self.game.assets.sound(f'sounds/{name}') if self.game.audio.enabled else None
        if sound:
            sound.set_volume(self.game.audio.sfx_volume)
            channel = sound.play(loops=loops)
            if channel:
                channel.set_volume(1)
                self.channels.append(channel)
            return channel
        return None

    def on_enter(self):
        self.game.audio.stop_music(fade_ms=180)
        self.ambience = self._play('intro_room.wav', loops=-1)

    def on_exit(self):
        for channel in self.channels:
            channel.stop()
        self.channels.clear()

    def update(self, dt):
        before = self.time
        self.time = min(DURATION, self.time + max(0, dt))
        if self.time >= DURATION - 1e-8 or self.game.input.pressed('pause'):
            self.game.scenes.replace(self.level)
            return
        for at, name in CUES:
            if before < at <= self.time:
                self._play(name)
        if self.time >= EMPTY_ROOM and self.ambience:
            self.ambience.stop()
            self.ambience = None
        elif self.ambience and self.time > EMPTY_ROOM-.3:
            self.ambience.set_volume((EMPTY_ROOM-self.time)/.3)
        if not self.game.reduce_effects and self.level.player.animator:
            self.level.player.animator.update(dt)

    def _label(self, surface, text, center, size, color='#FFF1CC'):
        scale = surface.get_width() / s.ANCHO_INTERNO
        image = self.game.assets.font(None, max(1, round(size * scale))).render(text, False, color)
        surface.blit(image, image.get_rect(center=(round(center[0] * scale), round(center[1] * scale))))

    def _room(self, surface):
        size = surface.get_size()
        scale = size[0] / s.ANCHO_INTERNO
        if size not in self.backgrounds:
            if len(self.backgrounds) >= 2:
                self.backgrounds.clear()
            self.backgrounds[size] = pygame.transform.scale(self.room, size).convert()
        canvas = self.backgrounds[size].copy()
        if not self.game.reduce_effects:
            window = pygame.Rect(round(90*scale),round(24*scale),round(40*scale),round(110*scale))
            rain = pygame.Surface(window.size,pygame.SRCALPHA)
            for index in range(7):
                x = round((5+index*5)*scale)
                y = round(((index*23+self.time*38)%110)*scale)
                pygame.draw.line(rain,(105,172,207,75),(x,y),(x,y+round(5*scale)),max(1,round(scale)))
            canvas.blit(rain,window)
        screen = pygame.Rect(*(round(value * scale) for value in SCREEN))
        if self.time >= 2:
            canvas.blit(pygame.transform.scale(self.landscape, screen.size), screen)
            veil = pygame.Surface(screen.size, pygame.SRCALPHA)
            veil.fill((6, 14, 28, 130 if self.time < 8 else 20))
            canvas.blit(veil, screen)
            if self.time < 8:
                self._label(canvas, 'CROWN QUEST', (240, 88), 23)
                self._label(canvas, 'v0.9 / SIN TERMINAR', (240, 109), 8, '#B8D9E2')
                button = pygame.Rect(round(206 * scale), round(128 * scale), round(68 * scale), round(18 * scale))
                canvas.fill('#173648' if self.time < 6.5 else '#287687', button)
                pygame.draw.rect(canvas, '#62DDE6', button, max(1, round(scale)))
                self._label(canvas, 'JUGAR' if self.time < 6.5 else 'INICIANDO', (240, 137), 12)
                progress = max(0, min(1, (min(self.time, 4.7) - 3) / 3.5))
                if self.time > 5.6:
                    progress += min(1, (self.time-5.6)/.9) * (1-progress)
                progress = progress * progress * (3 - 2 * progress)
                pointer = pygame.Vector2(310, 115).lerp((246, 140), progress)
                self._cursor(canvas, pointer, scale)
            elif not self.game.reduce_effects:
                for index in range(5):
                    patch = pygame.Rect(screen.x + index * screen.w // 5, screen.y + index * screen.h // 6,
                                        max(1, screen.w // 3), max(2, round(3 * scale)))
                    draw_signal_patch(canvas, patch.clip(screen), index, int(self.time * 4) % 3, 150)
        surface.blit(canvas, (0, 0))

    @property
    def shot(self):
        for end, name in ((2, 'room'), (4, 'mouse'), (6.5, 'screen'), (8, 'reaction'),
                          (11.8, 'pull'), (12.8, 'null'), (14.5, 'fall')):
            if self.time < end:
                return name
        return 'wake'

    @staticmethod
    def absorption_pose(time):
        return PrologueActor.pose_index(time)

    def cursor_pose(self):
        if 6.5 <= self.time < 6.8:
            return 3
        if not self.game.reduce_effects:
            if 4.7 <= self.time < 5.2:
                return 1
            if 5.2 <= self.time < 5.6:
                return 2
        return 0

    def _cursor(self, surface, pointer, scale):
        if not self.cursor_frames:
            pygame.draw.polygon(surface, '#FFF1CC', [(round((pointer.x+x)*scale), round((pointer.y+y)*scale))
                                for x,y in ((0,0),(0,10),(4,6),(9,6))])
            return
        index = self.cursor_pose()
        frame = self.cursor_frames[index]
        ratio = 12*scale/self.cursor_height
        image = pygame.transform.scale(frame, (max(1, round(frame.get_width()*ratio)), max(1, round(frame.get_height()*ratio))))
        tip = self.cursor_tips[index]
        surface.blit(image, (round(pointer.x*scale-tip[0]*ratio), round(pointer.y*scale-tip[1]*ratio)))

    def _person(self, surface):
        self.actor.draw(surface, self.time, self.game.reduce_effects, SCREEN)

    def _fall(self, surface):
        size = surface.get_size()
        if size not in self.void_backgrounds:
            if len(self.void_backgrounds) >= 2:
                self.void_backgrounds.clear()
            background = pygame.transform.scale(self.void,size).convert()
            veil = pygame.Surface(size,pygame.SRCALPHA)
            veil.fill((5,9,23,205))
            background.blit(veil,(0,0))
            self.void_backgrounds[size] = background
        surface.blit(self.void_backgrounds[size], (0,0))
        scale = surface.get_width() / s.ANCHO_INTERNO
        phase = 0 if self.game.reduce_effects else int(self.time * 5)
        for number in range(8):
            y = (number * 43 - phase * 9) % 270
            draw_signal_patch(surface, pygame.Rect(round((20 + number * 59 % 420)*scale),
                              round(y*scale), round(30*scale), max(1, round(3*scale))), number, phase % 3, 100)
        frames, reference = self.fall_frames
        progress = (self.time - 12.8) / 1.7
        image, pivot = frames[0 if self.game.reduce_effects else min(len(frames)-1,int(progress*len(frames))) ]
        y = 150 if self.game.reduce_effects else 40 + 250 * progress ** 2
        draw_character(surface, (image, pivot, reference), (240*scale, y*scale), 56*scale)

    def _render(self, surface):
        reduced = self.game.reduce_effects
        shot = self.shot
        if shot == 'mouse':
            pygame.transform.scale(self.mouse, surface.get_size(), surface)
            subtitle = ''
        elif shot in ('room', 'screen', 'reaction', 'pull'):
            self._room(surface)
            if shot == 'screen':
                scale = surface.get_width() / s.ANCHO_INTERNO
                crop = SCREEN.inflate(48, 36)
                crop = pygame.Rect(*(round(value * scale) for value in crop))
                image = surface.subsurface(crop).copy()
                pygame.transform.scale(image, surface.get_size(), surface)
            if shot in ('room', 'reaction', 'pull'):
                self._person(surface)
            if shot == 'pull' and 8 <= self.time < 8.45:
                # Inserto fijo de mano/mesa: el contacto se lee antes de perder el apoyo.
                scale = surface.get_width()/s.ANCHO_INTERNO
                crop = pygame.Rect(*(round(value*scale) for value in (130,115,260,146)))
                image = surface.subsurface(crop).copy()
                pygame.transform.scale(image,surface.get_size(),surface)
            subtitle = '¿Qué...?' if shot == 'reaction' and self.time < 7.6 else ''
            if shot == 'pull' and 8.6 <= self.time < 9.3:
                subtitle = '¡No!'
        elif shot == 'null':
            surface.fill('#080E1B')
            self._label(surface, 'heroe = NULL', (240, 119), 34)
            subtitle = ''
        elif shot == 'fall':
            self._fall(surface)
            subtitle = ''
        else:
            if not self.level.draw_presentation(surface):
                layer = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO))
                self.level.draw(layer)
                pygame.transform.scale(layer, surface.get_size(), surface)
            subtitle = '' if self.time < 15.3 else '¿Dónde estoy?' if self.time < 16.5 else 'A / D: moverte    Espacio: saltar'
        scale = surface.get_width() / s.ANCHO_INTERNO
        if not reduced and (self.time < .25 or 14.5 <= self.time < 15.1):
            opacity = 1-self.time/.25 if self.time < .25 else 1-(self.time-14.5)/.6
            fade = pygame.Surface(surface.get_size())
            fade.fill('#080E1B')
            fade.set_alpha(round(255*opacity))
            surface.blit(fade,(0,0))
        for y, height in ((0, 24), (246, 24)):
            surface.fill('#080E1B', (0, round(y * scale), surface.get_width(), round(height * scale)))
        if subtitle:
            self._label(surface, subtitle, (240, 254), 14)
        self._label(surface, 'Esc / Start: omitir', (425, 264), 8, '#9FB7C9')

    def draw(self, surface):
        self._render(surface)

    def draw_presentation(self, surface):
        self._render(surface)
        return True
