"""Presentación de Chrome: desierto lateral, criaturas nativas y antenas legibles."""
from niveles._07_chrome import config as cfg
import math
import pygame
import numpy as np
import settings as s
from general.entities.character_art import CHARACTER_STATES, animation_frames, character_frame, draw_character
from niveles._07_chrome.enemigos.cactus import Cactus
from niveles._07_chrome.enemigos.pterodactyl import Pterodactyl
from niveles._07_chrome.jefes.chrome_dino import ChromeDino
from general.fx.digital_corruption import draw_signal_patch
from niveles._01_pradera.arte.pradera_art import PraderaArt


class OfflineArt:
    SOURCES = ('art/offline/fondo_v1.png', 'art/offline/dino_fuente_v1.png',
               'art/offline/desierto_fuente_v1.png')
    FLOOR_ROW = 14
    CACHE_LIMIT = 64
    BIRD_WIDTH = cfg.SIN_CONEXION_ARTE_AVE_ANCHO
    GROUND = '#9DA5AD'

    @staticmethod
    def draw_breeze(surface,view,time,reduced,scale):
        """Trazos de viento en el fondo; sin partículas sobre la zona de apoyo."""
        if reduced:return
        for index,y in enumerate((98,132,165)):
            travel = (time*12+index*109) % 560
            x = travel-40-(view.x*.15)%90
            y = y-view.y+math.sin(time*.8+index)*2
            if not 35<y<190:continue
            points = [(round((x+i*5)*scale),round((y+math.sin(i*.8+index))*scale)) for i in range(6)]
            pygame.draw.lines(surface,'#AEB5B5',False,points,max(1,round(scale)))

    def draw_checkpoint(self,surface,dest,checkpoint,level,scale):
        """Marcador del navegador; fijarlo no equivale a reparar la conexión."""
        x,y = dest.centerx,dest.bottom
        color = '#34776E' if checkpoint.active else '#62738B'
        stroke = max(1,round(scale))
        card = pygame.Rect(round(x-8*scale),round(y-20*scale),round(16*scale),round(20*scale))
        pygame.draw.rect(surface,'#25364B',card)
        pygame.draw.rect(surface,'#DCE4E8',card.inflate(-2*scale,-2*scale))
        pygame.draw.line(surface,color,(card.left+scale,card.top+3*scale),(card.right-scale,card.top+3*scale),max(1,round(3*scale)))
        ribbon = [(x-4*scale,y-14*scale),(x+4*scale,y-14*scale),(x+4*scale,y-4*scale),(x,y-7*scale),(x-4*scale,y-4*scale)]
        pygame.draw.polygon(surface,color,ribbon)
        if checkpoint.active:
            pygame.draw.lines(surface,'#C6EEE1',False,[(x-2*scale,y-11*scale),(x,y-9*scale),(x+3*scale,y-12*scale)],stroke)
        flash = level.checkpoint_flash
        if flash and flash[0]==checkpoint.rect.centerx and not level.game.reduce_effects:
            p = (level.time-flash[1])/.7
            if 0<=p<1:pygame.draw.rect(surface,'#79ADAA',card.inflate(round(p*10*scale),round(p*8*scale)),stroke)
        if checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            font = self.assets.font(None,max(10,round(8*scale)))
            label = font.render('Punto fijado' if checkpoint.active else 'Punto de reaparición',False,'#D6E8E4')
            left = max(3,min(surface.get_width()-label.get_width()-3,x-label.get_width()/2))
            box = label.get_rect(topleft=(round(left),round(card.top-12*scale))).inflate(4*scale,2*scale)
            pygame.draw.rect(surface,'#25364B',box)
            surface.blit(label,label.get_rect(center=box.center))

    def __init__(self, assets, character, tilemap):
        self.assets = assets
        self.background = assets.image(self.SOURCES[0])
        if min(self.background.get_size()) < 270:
            raise ValueError('Fondo de Chrome incompleto')
        self.dino = self._split(assets.image(self.SOURCES[1]))
        self.desert = self._split(assets.image(self.SOURCES[2]))
        stone = self.desert[7]
        self.ground_cap = stone.subsurface((0, 0, stone.get_width(), max(1, round(stone.get_height()*.4))))
        self.dino_height = max(frame.get_height() for frame in self.dino)
        self.bird_width = max(frame.get_width() for frame in self.desert[:4])
        self.bird_pivots = []
        for frame in self.desert[:4]:
            rgb = pygame.surfarray.array3d(frame)
            cyan = ((rgb[:, :, 1] > 130) & (rgb[:, :, 2] > 130)
                    & (rgb[:, :, 0] < 150) & (rgb[:, :, 1] > rgb[:, :, 0] * 1.2))
            points = np.argwhere(cyan)
            if not len(points):
                raise ValueError('Falta el apoyo ocular del pterodáctilo')
            self.bird_pivots.append(pygame.Vector2(points.mean(axis=0)))
        self.animations = {state: animation_frames(assets, character, state) for state in CHARACTER_STATES}
        self.ui = assets.font(None, 13)
        self.small = assets.font(None, 12)
        self.warn_icon = self.ui.render('!', False, '#96651B')
        self.cache = {}
        self.backgrounds = {}
        self.wall_x = next((col * s.TAMANO_BALDOSA for row in tilemap.layers['glitch_walls']
                            for col, cell in enumerate(row) if cell), tilemap.width)

    @staticmethod
    def _split(source):
        if not source.get_masks()[3]:
            raise ValueError('La hoja requiere transparencia')
        width, height = source.get_size()
        frames = []
        for row in range(2):
            for col in range(4):
                x, y = round(col*width/4), round(row*height/2)
                rect = pygame.Rect(x, y, round((col+1)*width/4)-x, round((row+1)*height/2)-y)
                frame = source.subsurface(rect)
                bounds = frame.get_bounding_rect(min_alpha=200)
                if not bounds.w or not bounds.h:
                    raise ValueError('Pose vacía en la hoja de Chrome')
                frames.append(frame.subsurface(bounds))
        return tuple(frames)

    def _scaled(self, frame, size, flip=False):
        size = max(1, round(size[0])), max(1, round(size[1]))
        key = id(frame), size, flip
        if key not in self.cache:
            if len(self.cache) >= self.CACHE_LIMIT:
                self.cache.clear()
            image = pygame.transform.scale(frame, size)
            self.cache[key] = pygame.transform.flip(image, True, False) if flip else image
        return self.cache[key]

    @staticmethod
    def dino_pose(boss, time, reduced):
        if boss.flash.active:
            return 7
        return {'warn': 3, 'charge': 4, 'jump': 5, 'roar': 6}.get(boss.state, 0)

    def draw_dino(self, surface, boss, rect, time, reduced, scale):
        frame = self.dino[self.dino_pose(boss, time, reduced)]
        factor = rect.h * scale / self.dino_height
        image = self._scaled(frame, (frame.get_width()*factor, frame.get_height()*factor), boss.facing > 0)
        surface.blit(image, image.get_rect(midbottom=(round(rect.centerx*scale), round(rect.bottom*scale))))
        if boss.state == 'warn':
            icon = self._scaled(self.warn_icon, (self.warn_icon.get_width()*scale,
                                                  self.warn_icon.get_height()*scale))
            body = image.get_rect(midbottom=(round(rect.centerx*scale), round(rect.bottom*scale)))
            x = body.left+body.w*.2 if boss.facing < 0 else body.right-body.w*.2
            surface.blit(icon, icon.get_rect(midbottom=(round(x), round(body.top-2*scale))))

    def _bird(self, surface, enemy, rect, time, reduced, scale):
        index = 1 if reduced else int(time*9) % 4
        frame = self.desert[index]
        factor = self.BIRD_WIDTH * scale / self.bird_width
        image = self._scaled(frame, (frame.get_width()*factor, frame.get_height()*factor))
        pivot = self.bird_pivots[index] * factor
        eye = pygame.Vector2((rect.left+2)*scale, (rect.centery-1)*scale)
        surface.blit(image, (round(eye.x-pivot.x), round(eye.y-pivot.y)))

    def _cactus(self, surface, rect, variant, scale):
        frame = self.desert[4+variant % 2]
        factor = rect.h*scale/frame.get_height()
        image = self._scaled(frame, (frame.get_width()*factor, rect.h*scale))
        surface.blit(image, image.get_rect(midbottom=(round(rect.centerx*scale), round(rect.bottom*scale))))

    def _antenna(self, layer, antenna, offset, current):
        rect = antenna.rect.move(-offset[0], -offset[1])
        color = '#287C74' if antenna.active else '#96651B' if antenna is current else '#6B7887'
        pygame.draw.rect(layer, '#D8E0E5', rect)
        pygame.draw.rect(layer, color, rect, 1)
        pygame.draw.line(layer, color, (rect.centerx, rect.top+5), (rect.centerx, rect.bottom-3), 2)
        for radius in (3, 6):
            pygame.draw.arc(layer, color, (rect.centerx-radius, rect.top+5-radius, radius*2, radius*2), .4, 2.7)
        for i in range(cfg.ANTENA_GOLPES):
            layer.fill(color if i < antenna.hits else '#B1BDC6', (rect.left+i*4, rect.bottom, 3, 2))
        label = self.small.render(str(antenna.order+1), False, color)
        layer.blit(label, label.get_rect(midbottom=(rect.centerx, rect.top-2)))

    def draw(self, surface, level):
        size = surface.get_size()
        scale = size[0]/s.ANCHO_INTERNO
        if size not in self.backgrounds:
            if len(self.backgrounds) >= 2:
                self.backgrounds.clear()
            self.backgrounds[size] = pygame.transform.scale(self.background, size)
        ox, oy = level.camera.offset
        shift = round(ox*.12*scale) % size[0]
        surface.blit(self.backgrounds[size], (-shift, 0))
        surface.blit(self.backgrounds[size], (size[0]-shift, 0))
        view = pygame.Rect(ox, oy, s.ANCHO_INTERNO, s.ALTO_INTERNO)
        self.draw_breeze(surface,view,level.time,level.game.reduce_effects,scale)
        layer = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO), pygame.SRCALPHA)
        view = pygame.Rect(ox, oy, s.ANCHO_INTERNO, s.ALTO_INTERNO)
        for tile in level.tilemap.tiles_in('solid', view):
            rect = tile.move(-ox, -oy)
            if tile.y == self.FLOOR_ROW*s.TAMANO_BALDOSA:
                rect.height = max(rect.h, s.ALTO_INTERNO-rect.y)
            layer.fill(self.GROUND, rect)
            pygame.draw.line(layer, '#E8E8DE', rect.topleft, (rect.right-1, rect.top), 2)
            pygame.draw.line(layer, '#596775', (rect.left, rect.top+3), (rect.right-1, rect.top+3))
            seed = tile.x//16*31 + tile.y//16*17
            for i in range(4):
                x, y = rect.left+(seed+i*7)%13, rect.top+7+(seed+i*11)%max(1,rect.h-9)
                layer.fill('#7E8994' if i%2 else '#B8BFC2', (x, y, 3, 2))
        for pickup in level.pickups:
            pickup.draw(layer, (ox, oy))
        for antenna in level.antennas:
            self._antenna(layer, antenna, (ox, oy), level._current_antenna())
        level.particles.draw(layer, (ox, oy), level.tilemap.solids_in(view))
        if level.game.debug['show_hitboxes']:
            level._draw_hitboxes(layer, (ox, oy))
        surface.blit(pygame.transform.scale(layer, size), (0, 0))
        # La cara superior ilustrada conserva la altura exacta de apoyo del mapa.
        stone = self.desert[7]
        cap = self.ground_cap
        ground_y = self.FLOOR_ROW*s.TAMANO_BALDOSA-oy
        if 0 <= ground_y < 270:
            image = self._scaled(cap, (128*scale, 12*scale))
            for x in range(-(ox % 128), 480, 128):
                surface.blit(image, (round(x*scale), round(ground_y*scale)))
        runs = []
        for tile in level.tilemap.tiles_in('platforms', view):
            if runs and runs[-1].top == tile.top and runs[-1].right == tile.left:
                runs[-1].width += tile.w
            else:
                runs.append(tile.copy())
        for rect in runs:
            rect = rect.move(-ox, -oy)
            height = rect.h
            image = self._scaled(stone, (rect.w*scale, height*scale))
            surface.blit(image, (round(rect.x*scale), round(rect.y*scale)))
        for checkpoint in level.checkpoints:
            if checkpoint.rect.inflate(70,40).colliderect(view):
                rect = checkpoint.rect.move(-ox,-oy)
                self.draw_checkpoint(surface,pygame.Rect(*(round(v*scale) for v in rect)),checkpoint,level,scale)
        current = level._current_antenna()
        if current is not None and not level.game.reduce_effects and current.rect.inflate(32,32).colliderect(view):
            phase = (level.time*.65)%1
            radius = (5+phase*9)*scale
            cx,cy = (current.rect.centerx-ox)*scale,(current.rect.top+5-oy)*scale
            ring = pygame.Rect(round(cx-radius),round(cy-radius),max(1,round(radius*2)),max(1,round(radius*2)))
            pygame.draw.arc(surface,'#668F9D',ring,.4,2.7,max(1,round(scale)))
        for tile in level.tilemap.tiles_in('glitch_walls', view):
            rect = tile.move(-ox, -oy)
            self._cactus(surface, rect, 0, scale)
            dest = pygame.Rect(*(round(v*scale) for v in rect))
            draw_signal_patch(surface, dest, 31, 0 if level.game.reduce_effects else int(level.time*8)%3, 110)
        for enemy in level.enemies:
            if not enemy.alive or not view.inflate(100, 100).colliderect(enemy.rect):
                continue
            rect = enemy.rect.move(-ox, -oy)
            if isinstance(enemy, ChromeDino):
                self.draw_dino(surface, enemy, rect, level.time, level.game.reduce_effects, scale)
            elif isinstance(enemy, Pterodactyl):
                self._bird(surface, enemy, rect, level.time, level.game.reduce_effects, scale)
            elif isinstance(enemy, Cactus):
                self._cactus(surface, rect, enemy.rect.x//s.TAMANO_BALDOSA, scale)
        if level.autoscroll:
            index = 1 if level.game.reduce_effects else 1+int(level.time*7)%2
            frame = self.dino[index]
            image = self._scaled(frame, (frame.get_width()*18*scale/self.dino_height,
                                         frame.get_height()*18*scale/self.dino_height), True)
            surface.blit(image, image.get_rect(bottomleft=(round(18*scale), round((205-oy)*scale))))
        player = level.player
        alpha = PraderaArt._player_alpha(level)
        if alpha:
            frame = character_frame(self.animations, player, level.game.reduce_effects,
                                    level.death_timer if level.dying else None)
            image, pivot, height = frame
            if alpha < 255:
                image = image.copy(); image.set_alpha(alpha)
            draw_character(surface, (image, pivot, height),
                           ((player.rect.centerx-ox)*scale, (player.rect.bottom-oy)*scale), 18*scale, player.facing)
        if sword := player.sword_rect():
            PraderaArt._draw_sword_arc(surface, pygame.Rect(*(round(v*scale) for v in sword.move(-ox,-oy))),
                                      player.facing, scale)
        level._post_fx(surface)
        self._ui(surface, level, scale)

    def _ui(self, surface, level, scale):
        ui = pygame.Surface((480, 270), pygame.SRCALPHA)
        ui.fill('#D8DFE6', (0, 0, 480, 23))
        title = 'Conexión restablecida' if level.ending else 'Chrome / Sin conexión'
        ui.blit(self.ui.render(title, False, '#25364B'), (8, 6))
        hud = pygame.Surface((145, 29), pygame.SRCALPHA)
        hud.fill((24, 37, 54, 225))
        player = level.player
        level.hud.draw(hud, player.hp, level.fragments_collected, level.fragments_total,
                       player.stability.value if player.glitch else None,
                       player.glitch.label if player.glitch else None)
        ui.blit(hud, (6, 31))
        connected = sum(antenna.active for antenna in level.antennas)
        if level.ending:
            progress = 1
            objective = 'CONEXION RESTABLECIDA'
        elif level.autoscroll:
            progress = max(0, min(1, player.rect.x/self.wall_x))
            objective = 'CARRERA  /  Espacio o A: saltar'
            if player.rect.right > self.wall_x-28*s.TAMANO_BALDOSA:
                objective = 'MURO ROTO  /  C o Y: usa Clip'
        else:
            progress = connected/max(1,len(level.antennas))
            current = level._current_antenna()
            objective = f'ANTENAS {connected}/3  /  X o J: golpear'
            if current:
                objective = f'Antena {current.order+1}: {current.hits}/{cfg.ANTENA_GOLPES} golpes / X-J'
        ui.fill('#25364B', (219, 31, 255, 28))
        ui.blit(self.small.render(objective, False, '#FFF1CC'), (225, 35))
        ui.fill('#596775', (225, 50, 242, 3))
        ui.fill('#63B6B2', (225, 50, round(242*progress), 3))
        boss = next((boss for boss in level.bosses if boss.active), None)
        if boss:
            labels = {'warn': '¡EMBESTIDA!  Salta o esquiva', 'jump': '¡CACTUS DESDE ARRIBA!',
                      'roar': '¡VIENEN PTERODACTILOS!', 'charge': 'Mantén la distancia'}
            message = labels.get(boss.state, 'Activa las antenas; la espada no lo daña')
            color = '#81531B' if boss.state == 'warn' else '#25364B'
            label = self.ui.render(message, False, '#FFF1CC')
            box = label.get_rect(center=(240, 80)).inflate(12, 8)
            ui.fill(color, box); ui.blit(label, label.get_rect(center=box.center))
            self._label(ui, f'FASE {boss.phase}   SEÑAL {connected}/3', (240, 103))
        if level.autoscroll:
            ahead = [enemy for enemy in level.enemies if isinstance(enemy, (Cactus, Pterodactyl))
                     and 0 < enemy.rect.left-player.rect.right < 90]
            if ahead:
                obstacle = min(ahead, key=lambda enemy: enemy.rect.left)
                message = 'CACTUS: salta' if isinstance(obstacle, Cactus) else (
                    'AVE BAJA: salta' if obstacle.rect.bottom > self.FLOOR_ROW*16-24 else
                    'AVE ALTA: pasa por abajo')
                label = self.ui.render(message, False, '#FFF1CC')
                box = label.get_rect(center=(240, 80)).inflate(12, 8)
                ui.fill('#81531B', box)
                ui.blit(label, label.get_rect(center=box.center))
        if level.banner.active:
            label = self.ui.render(level.banner_text, False, '#FFF1CC')
            box = label.get_rect(center=(240, 125)).inflate(12, 8)
            ui.fill('#25364B', box); ui.blit(label, label.get_rect(center=box.center))
        ui.fill('#D8DFE6', (0, 255, 480, 15))
        footer = 'Esc / Start: omitir' if level.ending else 'Espacio/A: salto  |  Shift/B: dash  |  C/Y: Clip'
        ui.blit(self.small.render(footer, False, '#344B63'), (8, 259))
        surface.blit(pygame.transform.scale(ui, surface.get_size()), (0, 0))

    def _label(self, surface, text, center):
        label = self.small.render(text, False, '#25364B')
        surface.blit(label, label.get_rect(center=center))
