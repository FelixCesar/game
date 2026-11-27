"""Editor ficticio y plataformas de texto, conservando mapa y cámara originales."""

import pygame

import settings as s
from general.entities.character_art import CHARACTER_STATES, animation_frames, character_frame, draw_character
from niveles._01_pradera.arte.pradera_art import PraderaArt
from niveles._06_bloc.arte.letter_art import LetterArt
from niveles._06_bloc.enemigos.loose_letter import LooseLetter
from niveles._06_bloc.jefes.supressor import Supressor
from niveles._06_bloc.arte.notepad_finish_art import NotepadFinishArt
from general.world.checkpoint_art import draw_exit_sign


class NotepadArt:
    ERASE_WARNING = 32
    ERASE_COLOR = '#A53D53'
    WORD_X = 384
    WORD_CELL = 12
    WORD_DONE = '#B8DDC8'
    WORD_NEXT = '#FFE3A0'
    WORD_PENDING = '#CAD3DF'

    PUZZLE_ROW = 20
    CLIP_ROW = 32
    HUD_SIZE = (145, 29)
    CHAPTERS = (
        (116, 'I / LA NOCHE', ('La noche tiembla en el cristal.', 'Una luz aprende a respirar.')),
        (76, 'II / EL VIAJERO', ('Un paso cruza la distancia.', 'La tinta sigue sus pisadas.')),
        (50, 'III / EL OLVIDO', ('El viento borra los caminos.', 'Mi nombre queda entre cenizas.')),
        (30, 'IV / LA GRIETA', ('Donde la pagina se quiebra,', 'un hilo de alba me sostiene.')),
        (12, 'V / EL UMBRAL', ('Si todo acaba en el silencio,', 'que mi voz vuelva a florecer.')),
    )
    POEM = tuple(line for _, _, lines in CHAPTERS for line in lines)

    @classmethod
    def objective(cls, level) -> str:
        """Guía contextual de los cuatro tramos del mapa del Bloc."""
        if level.bosses and any(getattr(b,'armed',False) for b in level.bosses):
            return '04 / Vence al Supresor para terminar'
        if level.word_done:
            return 'Guardado: vuelve al escritorio'
        if level.player.rect.bottom <= cls.PUZZLE_ROW * s.TAMANO_BALDOSA:
            return '04 / GUARDAR: golpea letras en orden'
        if any(chaser.active for chaser in level.chasers):
            return '02 / BORRADO: sigue subiendo'
        if level.player.rect.bottom <= cls.CLIP_ROW * s.TAMANO_BALDOSA:
            return '03 / CLIP: C / Y atraviesa el muro'
        if level.player.rect.bottom>80*s.TAMANO_BALDOSA:return '00 / BORRADOR: explora y sigue subiendo'
        return '01 / Sube entre los parrafos'

    def draw_exit(self, surface: pygame.Surface, level, offset: tuple[int, int]) -> None:
        """La salida conserva su zona real, cerrada o lista tras guardar."""
        for exit in level.exits:
            self.finish_art.draw_door(surface,exit.rect.move(-offset[0],-offset[1]),level.word_done,level.letter_keys,1)

    def draw_document(self, surface: pygame.Surface, offset: tuple[int, int],
                      time: float = 0, reduced: bool = True) -> None:
        """Notas tenues en los espacios vacíos, detrás del terreno y las letras."""
        ox, oy = offset
        for row, title, lines in self.CHAPTERS:
            x, y = 258 - ox, row * s.TAMANO_BALDOSA - oy
            if -64 < y < s.ALTO_INTERNO:
                pygame.draw.line(surface, '#D6DCE0', (x, y - 5), (x + 178, y - 5))
                surface.blit(self.text.render(title, False, '#8D9DAA'), (x, y))
                for i, line in enumerate(lines):
                    surface.blit(self.text.render(line, False, '#B7BEC2'), (x, y + 17 + 13 * i))
                if reduced or int(time/0.65)%2==0:
                    caret_x = x+self.text.size(lines[-1])[0]+3
                    pygame.draw.line(surface,'#839CA8',(caret_x,y+30),(caret_x,y+40))
                if 36<y<240:
                    pygame.draw.polygon(surface,'#9CAEB9',((20,y-2),(25,y-2),(25,y+7),(22,y+5),(20,y+7)))

    def draw_savepoint(self,surface,dest,checkpoint,level,scale):
        """Disquete del editor: se mantiene separado del puzzle de la última palabra."""
        stroke = max(1,round(scale))
        x,y = dest.centerx,dest.bottom
        body = pygame.Rect(round(x-8*scale),round(y-19*scale),round(16*scale),round(19*scale))
        color = '#35786D' if checkpoint.active else '#556E8B'
        pygame.draw.rect(surface,'#25364B',body)
        pygame.draw.rect(surface,color,body.inflate(-2*scale,-2*scale))
        label = pygame.Rect(round(x-5*scale),round(y-17*scale),round(10*scale),round(6*scale))
        pygame.draw.rect(surface,'#E9E3D4',label)
        pygame.draw.line(surface,'#A3A9A8',(label.x+scale,label.centery),(label.right-scale,label.centery),stroke)
        slot = pygame.Rect(round(x-5*scale),round(y-8*scale),round(10*scale),round(6*scale))
        pygame.draw.rect(surface,'#C8D4D7',slot)
        pygame.draw.rect(surface,'#4B6374',(slot.x+2*scale,slot.y+scale,3*scale,4*scale))
        if checkpoint.active:
            pygame.draw.lines(surface,'#C3F2D9',False,[(body.right-6*scale,body.top+10*scale),
                              (body.right-4*scale,body.top+12*scale),(body.right-scale,body.top+8*scale)],stroke)
        flash = level.checkpoint_flash
        if flash and flash[0]==checkpoint.rect.centerx and not level.game.reduce_effects:
            p = (level.time-flash[1])/.7
            if 0<=p<1:
                ring = body.inflate(round(p*10*scale),round(p*6*scale))
                pygame.draw.rect(surface,'#77AA9A',ring,stroke)
        if checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            font = level.game.assets.font(None,max(10,round(8*scale)))
            text = font.render('Reaparición activa' if checkpoint.active else 'Punto de reaparición',False,'#2F5C59')
            left = max(3,min(surface.get_width()-text.get_width()-3,x-text.get_width()/2))
            plate = text.get_rect(topleft=(round(left),round(body.top-13*scale))).inflate(4*scale,2*scale)
            pygame.draw.rect(surface,'#E8EEE8',plate)
            surface.blit(text,text.get_rect(center=plate.center))

    def draw_status(self, surface: pygame.Surface, level) -> None:
        """Muestra el orden real del puzzle sin modificar letras ni colisiones."""
        surface.fill('#E3E7ED', (0, 256, s.ANCHO_INTERNO, 14))
        player = level.player
        status = f'Ln {player.rect.bottom // 16:02}  Col {player.rect.centerx // 16:02}  UTF-8'
        surface.blit(self.text.render(status, False, '#344B63'), (8, 258))
        label = 'GUARDADO' if level.word_done else 'CLAVE'
        surface.blit(self.text.render(label, False, '#344B63'), (322, 258))
        for i, key in enumerate(sorted(level.letter_keys, key=lambda key: key.order)):
            color = self.WORD_DONE if key.lit else self.WORD_NEXT if key.order == level.next_letter else self.WORD_PENDING
            rect = pygame.Rect(self.WORD_X + i * self.WORD_CELL, 257, self.WORD_CELL - 1, 12)
            surface.fill(color, rect)
            text = self.text.render(key.letter, False, '#172C45')
            surface.blit(text, text.get_rect(center=rect.center))

    def __init__(self, assets, character):
        self.finish_art=NotepadFinishArt(assets)
        self.text = pygame.font.SysFont('consolas,couriernew,dejavusansmono', 11)
        self.ui = assets.font(None, 14)
        self.animations = {state: animation_frames(assets, character, state) for state in CHARACTER_STATES}
        self.letters = {glyph: LetterArt(assets, glyph) for glyph in LooseLetter.GLYPHS}

    def draw_note(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        """Instrucciones como una hoja doblada, dentro del cartel original."""
        surface.fill('#25364B', rect)
        paper = rect.inflate(-2, -2)
        surface.fill('#FFE3A0', paper)
        pygame.draw.polygon(surface, '#C6AA62',
                            [(paper.right - 5, paper.top), (paper.right, paper.top + 5),
                             (paper.right - 5, paper.top + 5)])
        for row in (6, 9, 12):
            pygame.draw.line(surface, '#7A633C', (rect.left + 3, rect.top + row),
                             (rect.right - 4, rect.top + row))

    def draw_key(self, surface: pygame.Surface, key, offset: tuple[int, int], next_letter: int) -> None:
        """Tecla del editor con el mismo rectángulo del objeto golpeable."""
        rect = key.rect.move(-offset[0], -offset[1])
        color = self.WORD_DONE if key.lit else self.WORD_NEXT if key.order == next_letter else '#F7F5EF'
        surface.fill('#25364B', rect)
        surface.fill(color, rect.inflate(-2, -2))
        pygame.draw.line(surface, '#FFFFFF', (rect.left + 2, rect.top + 1),
                         (rect.right - 3, rect.top + 1))
        pygame.draw.line(surface, '#7B90A5', (rect.left + 1, rect.bottom - 2),
                         (rect.right - 2, rect.bottom - 2))
        text = self.text.render(key.letter, False, '#172C45')
        surface.blit(text, text.get_rect(center=rect.center))

    def draw_platform(self, surface, rect, row, erasing=0):
        surface.fill('#F0DBDE' if erasing else '#E0E8F1', rect)
        surface.fill('#25364B', (rect.x, rect.y, rect.w, 2))
        words = self.POEM[max(0,(116-row)//4) % len(self.POEM)].split()
        while len(words)>1 and self.text.size(' '.join(words))[0]>rect.w-4:
            words.pop()
        text = self.text.render(' '.join(words), False, '#172C45')
        width = max(0, round((rect.w - 4) * (1 - erasing)))
        surface.blit(text, (rect.x + 2, rect.y + 3), pygame.Rect(0, 0, width, rect.h - 3))
        if erasing:
            pygame.draw.line(surface, self.ERASE_COLOR, (rect.left + 2, rect.bottom - 3),
                             (rect.right - 3, rect.bottom - 3))
            pygame.draw.line(surface, self.ERASE_COLOR, (rect.right - 4, rect.top + 4),
                             (rect.right - 4, rect.bottom - 4), 2)

    def draw_chasers(self, surface, level, offset):
        for chaser in level.chasers:
            if not chaser.active and chaser.y >= chaser.start_y:
                continue
            y = round(chaser.y - offset[1])
            top = max(0, min(surface.get_height(), y))
            erased = pygame.Rect(0, top, surface.get_width(), surface.get_height() - top)
            surface.fill('#E8D9DE', erased)
            phase = 0 if level.game.reduce_effects else int(level.time * 12) % 12
            for row in range(top + 8, surface.get_height(), 12):
                for x in range(phase, surface.get_width(), 24):
                    pygame.draw.line(surface, '#D2B6C0', (x, row), (x + 6, row - 3))
            if 0 <= y < surface.get_height():
                surface.fill(self.ERASE_COLOR, (0, y, surface.get_width(), 2))
                x = surface.get_width() - 24
                pygame.draw.line(surface, '#63263D', (x, y - 8), (x, y + 9), 3)
                for end in (y - 8, y + 9):
                    pygame.draw.line(surface, '#63263D', (x - 4, end), (x + 4, end), 2)

    def draw(self, surface, level):
        layer = pygame.Surface((s.ANCHO_INTERNO, s.ALTO_INTERNO))
        layer.fill('#F6F4ED')
        ox, oy = level.camera.offset
        view = pygame.Rect(ox, oy, s.ANCHO_INTERNO, s.ALTO_INTERNO)
        layer.fill('#E9ECF0', (0, 36, 16, 220))
        pygame.draw.line(layer, '#D0D7DF', (16, 36), (16, 255))
        for y in range((oy // 24) * 24, view.bottom + 24, 24):
            line = self.text.render(f'{y // 24 + 1:02}', False, '#C2C5CB')
            layer.blit(line, (2, y - oy))
        self.draw_document(layer, (ox, oy),level.time,level.game.reduce_effects)
        for tile in level.tilemap.tiles_in('solid', view):
            rect = tile.move(-ox, -oy)
            layer.fill('#D2DBE6', rect)
            row, col = tile.y // 16, tile.x // 16
            if row == 0 or not level.tilemap.layers['solid'][row - 1][col]:
                layer.fill('#7B90A5', (rect.x, rect.y, rect.w, 1))
        platforms = level.tilemap.layers.get('platforms', [])
        for row in range(max(0, view.top // 16), min(len(platforms), view.bottom // 16 + 1)):
            col = 0
            while col < level.tilemap.cols:
                if not platforms[row][col]:
                    col += 1
                    continue
                start = col
                while col < level.tilemap.cols and platforms[row][col]:
                    col += 1
                self.draw_platform(layer, pygame.Rect(start * 16 - ox, row * 16 - oy,
                                                     (col - start) * 16, 16), row,
                                   self.erasing(level, row * 16))
        for tile in level.tilemap.tiles_in('glitch_walls', view):
            rect = tile.move(-ox, -oy)
            layer.fill('#D9EDF2', rect)
            for y in range(rect.top + 3, rect.bottom, 5):
                pygame.draw.line(layer, '#8B3E59', (rect.left + 2, y), (rect.right - 2, y - 2), 1)
            pygame.draw.rect(layer, '#177A94', rect, 1)
        self.draw_exit(layer, level, (ox, oy))
        level.particles.draw(layer, (ox, oy), level.tilemap.solids_in(view))
        for entity in (*level.talkers, *level.pickups, *level.letter_keys, *level.enemies):
            if entity in level.talkers:
                self.draw_note(layer, entity.rect.move(-ox, -oy))
            elif entity in level.letter_keys:
                self.draw_key(layer, entity, (ox, oy), level.next_letter)
            elif not isinstance(entity, (LooseLetter,Supressor)):
                entity.draw(layer, (ox, oy))
        self.draw_chasers(layer, level, (ox, oy))
        if level.game.debug['show_hitboxes']:
            level._draw_hitboxes(layer, (ox, oy))
        pygame.transform.scale(layer, surface.get_size(), surface)
        scale = surface.get_width() / s.ANCHO_INTERNO
        for checkpoint in level.checkpoints:
            if checkpoint.rect.inflate(70,40).colliderect(view):
                rect = checkpoint.rect.move(-ox,-oy)
                dest = pygame.Rect(*(round(v*scale) for v in rect))
                self.draw_savepoint(surface,dest,checkpoint,level,scale)
        for exit in level.exits:
            self.finish_art.draw_door(surface,exit.rect.move(-ox,-oy),level.word_done,level.letter_keys,scale)
            if exit.rect.inflate(96,48).colliderect(level.player.rect):
                rect = exit.rect.move(-ox,-oy)
                dest = pygame.Rect(*(round(v*scale) for v in rect))
                title = 'Volver al escritorio' if level.word_done else (
                    'El Supresor bloquea la salida' if any(getattr(b,'armed',False) for b in level.bosses)
                    else 'El último verso está incompleto')
                draw_exit_sign(surface,dest,level.game.assets,scale,title,level.word_done)
        for enemy in level.enemies:
            if isinstance(enemy,Supressor):
                self.finish_art.draw_boss(surface,enemy,(ox,oy),scale,level.game.reduce_effects)
            elif isinstance(enemy, LooseLetter):
                art = self.letters[enemy.glyph]
                art.draw(surface, enemy.rect.move(-ox, -oy),
                         art.pose(enemy, level.game.reduce_effects), scale)
        for rect, remaining, glyph in level.letter_defeats:
            self.letters[glyph].draw_defeat(surface, rect.move(-ox, -oy), remaining, scale,
                                          level.game.reduce_effects)
        player = level.player
        alpha = PraderaArt._player_alpha(level)
        if alpha:
            frame = character_frame(self.animations, player, level.game.reduce_effects,
                                    level.death_timer if level.dying else None)
            image, pivot, height = frame
            if alpha < 255:
                image = image.copy()
                image.set_alpha(alpha)
            draw_character(surface, (image, pivot, height),
                           ((player.rect.centerx - ox) * scale, (player.rect.bottom - oy) * scale),
                           18 * scale, player.facing)
        if sword := player.sword_rect():
            PraderaArt._draw_sword_arc(surface, pygame.Rect(*(round(v * scale) for v in sword.move(-ox, -oy))),
                                       player.facing, scale)
        level._post_fx(surface)
        ui = pygame.Surface(layer.get_size(), pygame.SRCALPHA)
        ui.fill('#182536', (0, 0, s.ANCHO_INTERNO, 21))
        ui.fill('#E3E7ED', (0, 21, s.ANCHO_INTERNO, 15))
        ui.blit(self.ui.render(('intercambio.txt' if level.word_done else '* sin_titulo.txt') + ' - Bloc de notas', False, '#F3F7FA'), (8, 4))
        ui.blit(self.text.render('Archivo  Editar  Ver', False, '#25364B'), (8, 23))
        guide = self.text.render(self.objective(level), False, '#344B63')
        ui.blit(guide, guide.get_rect(midright=(s.ANCHO_INTERNO - 8, 28)))
        pygame.draw.line(ui, '#A5B9CC', (433, 11), (440, 11))
        pygame.draw.rect(ui, '#A5B9CC', (450, 5, 8, 8), 1)
        pygame.draw.line(ui, '#F5B1AE', (467, 6), (472, 11), 1)
        pygame.draw.line(ui, '#F5B1AE', (472, 6), (467, 11), 1)
        self.draw_status(ui, level)
        ui.fill('#D8DEE6', (476, 36, 4, 220))
        travel = max(1, level.tilemap.height - s.ALTO_INTERNO)
        thumb_y = 36 + round(min(1, max(0, oy / travel)) * 196)
        ui.fill('#7B90A5', (477, thumb_y, 2, 24))
        hud = pygame.Surface(self.HUD_SIZE, pygame.SRCALPHA)
        hud.fill((*s.COLOR_CONTORNO, 220), (0, 0, 145, 29))
        level.hud.draw(hud, player.hp, level.fragments_collected, level.fragments_total,
                       player.stability.value if player.glitch else None,
                       player.glitch.label if player.glitch else None)
        ui.blit(hud, (4, 40))
        active_boss=next((b for b in level.bosses if isinstance(b,Supressor) and b.armed),None)
        if active_boss:
            label=self.text.render(f'SUPRESOR {active_boss.hp}/{active_boss.max_hp}: '+('LLEGADA' if active_boss.state in ('arrival','land') else 'GOLPEA' if active_boss.can_be_hit(player) else 'ESQUIVA'),False,'#FFF1CC')
            box=label.get_rect(topright=(476,43)).inflate(8,6);ui.fill('#40245F',box);ui.blit(label,label.get_rect(center=box.center))
        elif any(chaser.active for chaser in level.chasers):
            ui.fill('#63263D', (292, 40, 184, 17))
            ui.blit(self.ui.render('BORRADO ACTIVO  ^ SUBE', False, '#FFF1F1'), (299, 43))
        elif not level.word_done and player.rect.bottom <= self.PUZZLE_ROW * s.TAMANO_BALDOSA:
            following = next(key for key in level.letter_keys if key.order == level.next_letter)
            hint = self.text.render(f'Golpea {following.letter}: X/J o X mando', False, '#172C45')
            box = hint.get_rect(topright=(476, 43)).inflate(8, 6)
            ui.fill(self.WORD_NEXT, box)
            ui.blit(hint, hint.get_rect(center=box.center))
        elif not level.word_done and player.rect.bottom <= self.CLIP_ROW * s.TAMANO_BALDOSA:
            hint = self.text.render('C / Y mando: usa Clip', False, '#172C45')
            box = hint.get_rect(topright=(476, 43)).inflate(8, 6)
            ui.fill('#D9EDF2', box)
            ui.blit(hint, hint.get_rect(center=box.center))
        if (talker := level._talker_near()) and not player.dead:
            hint = self.ui.render('W: leer', False, '#FFF1C1')
            box = hint.get_rect(midbottom=(talker.rect.centerx - ox, talker.rect.top - oy - 3)).inflate(6, 4)
            ui.fill('#25364B', box)
            ui.blit(hint, hint.get_rect(center=box.center))
        if level.banner.active and not (any(chaser.active for chaser in level.chasers)
                                         and level.banner_text == 'Sube: el cursor borra el texto'):
            label = self.ui.render(level.banner_text, False, '#FFF1C1')
            box = label.get_rect(center=(240, 78)).inflate(10, 6)
            ui.fill('#63263D' if level.banner_text.startswith('Orden incorrecto') else '#25364B', box)
            ui.blit(label, label.get_rect(center=box.center))
        surface.blit(pygame.transform.scale(ui, surface.get_size()), (0, 0))

    @classmethod
    def erasing(cls, level, platform_y):
        for chaser in level.chasers:
            distance = chaser.y - platform_y
            if chaser.active and 0 <= distance < cls.ERASE_WARNING:
                if level.game.reduce_effects:
                    return .5
                return 1 - distance / cls.ERASE_WARNING
        return 0
