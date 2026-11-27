"""Word en resolución nativa: documento, páginas móviles, erratas y Autocorrector."""
import math
import pygame
import settings as s
from general.entities.character_art import CHARACTER_STATES, animation_frames, character_frame, draw_character
from niveles._08_word.jefes.autocorrector import Autocorrector
from niveles._08_word.enemigos.correction_mark import CorrectionMark
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp
from niveles._01_pradera.arte.pradera_art import PraderaArt
from general.world.checkpoint_art import draw_exit_sign

class WordArt:
    SOURCES = ('art/word/fondo_v1.png', 'art/word/autocorrector_fuente_v1.png')
    MANUSCRIPT = (
        ('I / EL NOMBRE','El personaje obedece.','Mi nombre es Pix.',('obedece','sin duda'),('soy Pix','elijo')),
        ('II / EL RUMBO','Nunca cambia de rumbo.','Puedo elegir otro camino.',('sin rumbo','repite'),('mi rumbo','cambia')),
        ('III / LA VOZ','No hace preguntas.','Mi voz también cuenta.',('silencio','orden'),('mi voz','cuenta')),
    )
    POSE_PIVOTS = ((278,181),(242,239),(340,186),(261,182))

    @staticmethod
    def draw_page_fold(layer,rect,time,reduced):
        fold = 5 if reduced else 5+round(math.sin(time*1.6)*2)
        pygame.draw.polygon(layer,'#C7D4E6',[(rect.right-fold,rect.bottom),(rect.right,rect.bottom-fold),(rect.right,rect.bottom)])
        pygame.draw.line(layer,'#7C94B5',(rect.right-fold,rect.bottom-1),(rect.right-1,rect.bottom-fold))

    def draw_review_point(self,surface,dest,checkpoint,level,scale):
        """Marcador de revisión de Word, independiente de los sellos del manuscrito."""
        x,y = dest.centerx,dest.bottom
        stroke = max(1,round(scale))
        color = '#287C74' if checkpoint.active else '#185ABD'
        paper = pygame.Rect(round(x-8*scale),round(y-22*scale),round(16*scale),round(22*scale))
        pygame.draw.rect(surface,'#526C91',paper.move(scale,scale))
        pygame.draw.rect(surface,'#FFF7E6',paper)
        pygame.draw.rect(surface,'#8DA0BD',paper,stroke)
        pygame.draw.polygon(surface,'#C3CFE1',[(paper.right-5*scale,paper.top),(paper.right,paper.top+5*scale),(paper.right-5*scale,paper.top+5*scale)])
        pygame.draw.rect(surface,color,(paper.left+scale,paper.top+4*scale,3*scale,15*scale))
        for row in (8,11,14):
            pygame.draw.line(surface,'#A3B1C1',(paper.left+6*scale,paper.top+row*scale),(paper.right-2*scale,paper.top+row*scale),stroke)
        if checkpoint.active:
            pygame.draw.lines(surface,color,False,[(x-scale,y-7*scale),(x+scale,y-5*scale),(x+5*scale,y-10*scale)],stroke)
        flash = level.checkpoint_flash
        if flash and flash[0]==checkpoint.rect.centerx and not level.game.reduce_effects:
            p = (level.time-flash[1])/.7
            if 0<=p<1:pygame.draw.rect(surface,'#79A89D',paper.inflate(round(p*10*scale),round(p*6*scale)),stroke)
        if checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            font = self.assets.font(None,max(10,round(8*scale)))
            label = font.render('Reaparición activa' if checkpoint.active else 'Punto de reaparición',False,'#FFF7E6')
            left = max(3,min(surface.get_width()-label.get_width()-3,x-label.get_width()/2))
            box = label.get_rect(topleft=(round(left),round(paper.top-12*scale))).inflate(4*scale,2*scale)
            pygame.draw.rect(surface,'#25364B',box)
            surface.blit(label,label.get_rect(center=box.center))

    def __init__(self, assets, character: str) -> None:
        self.assets = assets
        self.background = assets.image(self.SOURCES[0])
        source = assets.image(self.SOURCES[1])
        if min(self.background.get_size()) < 270 or not source.get_masks()[3]:
            raise ValueError('Arte de Word incompleto')
        self.frames = []
        self.pivots = []
        width, height = source.get_size()
        for row in range(2):
            for col in range(2):
                x, y = (round(col * width / 2), round(row * height / 2))
                frame = source.subsurface((x, y, round((col + 1) * width / 2) - x, round((row + 1) * height / 2) - y))
                bounds = frame.get_bounding_rect(min_alpha=200)
                if not bounds.w or not bounds.h:
                    raise ValueError('Pose vacía del Autocorrector')
                frame = frame.subsurface(bounds)
                self.frames.append(frame)
                # Apoyos revisados para conservar ojos y cristal entre poses.
                self.pivots.append(pygame.Vector2(self.POSE_PIVOTS[row * 2 + col]))
                if not frame.get_rect().collidepoint(self.pivots[-1]):
                    raise ValueError('Apoyo del Autocorrector fuera de la pose')
        self.reference = max((frame.get_height() for frame in self.frames))
        self.animations = {state: animation_frames(assets, character, state) for state in CHARACTER_STATES}
        self.font = assets.font(None, 13)
        self.small = assets.font(None, 12)
        self.cache = {}
        self.backgrounds = {}
        self.overlay = None

    def platform_text(self,level,x):
        section=next((i for i,seal in enumerate(level.seals) if x<seal.gate_col*16),len(self.MANUSCRIPT)-1)
        seal=level.seals[section]
        lines=self.MANUSCRIPT[section][4 if seal.key in level.revisions else 3]
        return lines[int(x//64)%len(lines)]

    def draw_manuscript(self,layer,level,offset):
        ox,oy=offset
        for index,seal in enumerate(level.seals):
            rect=pygame.Rect(seal.rect.left-224-ox,82-oy,204,84)
            if not layer.get_rect().colliderect(rect):continue
            title,original,revised,_,_=self.MANUSCRIPT[index]
            done=seal.key in level.revisions
            layer.fill('#D3DCE6',rect.move(2,3));layer.fill('#FFF7E6',rect)
            pygame.draw.line(layer,'#185ABD',rect.topleft,(rect.right-1,rect.top),2)
            layer.blit(self.font.render(title,False,'#185ABD'),(rect.x+9,rect.y+8))
            text=self.small.render(original,False,'#8993A2' if done else '#25364B')
            position=(rect.x+9,rect.y+31);layer.blit(text,position)
            if done:
                pygame.draw.line(layer,'#A63D52',(position[0],position[1]+5),
                                 (position[0]+text.get_width(),position[1]+5))
                layer.blit(self.small.render(revised,False,'#287C74'),(rect.x+9,rect.y+52))
            else:
                layer.blit(self.small.render('Versión impuesta',False,'#A63D52'),(rect.x+9,rect.y+59))

    def draw_stamp(self,layer,stamp,offset,reduced):
        if not stamp.alive:return
        phase=stamp.time%(stamp.WARNING+stamp.ACTIVE+stamp.REST)
        state=stamp.state;area=stamp.area.move(-offset[0],-offset[1])
        if state=='rest' and phase-stamp.WARNING-stamp.ACTIVE>=.28:return
        stamp.draw(layer,offset)
        if state=='warn':
            approach=0 if reduced else max(0,min(1,(phase/stamp.WARNING-.65)/.35))
            bottom=area.top-28+round(20*approach)
            pygame.draw.line(layer,'#96651B',(area.left,area.top-2),
                             (area.left+round(area.w*phase/stamp.WARNING),area.top-2),2)
        elif state=='active':bottom=area.bottom
        else:
            retreat=1 if reduced else min(1,(phase-stamp.WARNING-stamp.ACTIVE)/.28)
            bottom=area.bottom-round(38*retreat)
        head=pygame.Rect(area.left,bottom-14,area.w,14)
        handle=pygame.Rect(head.centerx-6,head.top-19,12,19)
        layer.fill('#25364B',handle);layer.fill('#5376A3',handle.inflate(-4,-2))
        cap=pygame.Rect(handle.centerx-12,handle.top-5,24,7)
        layer.fill('#25364B',cap);layer.fill('#8AAAD0',cap.inflate(-2,-2))
        layer.fill('#25364B',head);layer.fill('#697B96',head.inflate(-2,-2))
        pygame.draw.line(layer,'#DCE7F4',(head.left+2,head.top+2),(head.right-3,head.top+2))
        layer.fill('#A63D52',(head.left+2,head.bottom-4,head.w-4,3))
        label=self.small.render('REVISAR',False,'#FFF7E6')
        layer.blit(label,label.get_rect(center=(head.centerx,head.centery-1)))

    def _paper(self, layer: str, rect: pygame.Rect, label='texto'):
        rect = pygame.Rect(rect.x, rect.y, rect.w, max(16, rect.h))
        layer.fill('#748EAE', rect.move(1, 2))
        layer.fill('#FFF7E6', rect)
        pygame.draw.line(layer, '#2F64AC', rect.topleft, (rect.right - 1, rect.top), 2)
        text = self.small.render(label, False, '#25364B')
        layer.blit(text, (rect.left + 4, rect.top + 3), pygame.Rect(0, 0, max(0, rect.w - 8), 12))
        for x in range(rect.left + 3, rect.right - 3, 6):
            pygame.draw.lines(layer, '#AE5264', False, [(x, rect.bottom - 2), (x + 2, rect.bottom - 3), (x + 4, rect.bottom - 2)])

    def _boss(self, surface: pygame.Surface, boss, offset: tuple[int, int], scale):
        index = 3 if boss.flash.active or boss.state == 'stagger' else {'warn': 1, 'cast': 2}.get(boss.state, 0)
        frame = self.frames[index]
        factor = 54 * scale / self.reference
        size = (max(1, round(frame.get_width() * factor)), max(1, round(frame.get_height() * factor)))
        flip = boss.facing > 0
        key = (index, size, flip)
        if key not in self.cache:
            if len(self.cache) > 24:
                self.cache.clear()
            image = pygame.transform.scale(frame, size)
            self.cache[key] = pygame.transform.flip(image, True, False) if flip else image
        pivot = self.pivots[index] * factor
        if flip:
            pivot.x = size[0] - pivot.x
        eye = pygame.Vector2((boss.rect.centerx - offset[0]) * scale, (boss.rect.top + 18 - offset[1]) * scale)
        surface.blit(self.cache[key], (round(eye.x - pivot.x), round(eye.y - pivot.y)))

    def _draw_exit(self,layer,rect,boss):
        layer.fill('#7387A0' if boss else '#287C74',rect)
        label=self.small.render('SALIR' if not boss else 'LOCK',False,'#FFF7E6')
        layer.blit(label,label.get_rect(center=rect.center))

    def _objectives(self,layer,level,offset):
        for seal in getattr(level,'seals',()):
            rect=seal.rect.move(-offset[0],-offset[1])
            done=seal.key in level.revisions
            layer.fill('#B8DDC8' if done else '#89384F',rect)
            label=self.small.render('REVISADO' if done else 'BORRAR',False,'#FFF7E6')
            layer.blit(label,label.get_rect(center=rect.center))

    def draw(self, surface: pygame.Surface, level) -> None:
        size = surface.get_size()
        if self.overlay is None or self.overlay.get_size() != size:
            self.overlay = pygame.Surface(size, pygame.SRCALPHA)
        scale = size[0] / 480
        if size not in self.backgrounds:
            if len(self.backgrounds) >= 2:
                self.backgrounds.clear()
            self.backgrounds[size] = pygame.transform.scale(self.background, size)
        ox, oy = level.camera.offset
        shift = round(ox * 0.1 * scale) % size[0]
        surface.blit(self.backgrounds[size], (-shift, 0))
        surface.blit(self.backgrounds[size], (size[0] - shift, 0))
        layer = pygame.Surface((480, 270), pygame.SRCALPHA)
        view = pygame.Rect(ox, oy, 480, 270)
        if level.level_id=='word':self.draw_manuscript(layer,level,(ox,oy))
        for tile in level.tilemap.tiles_in('solid', view):
            rect = tile.move(-ox, -oy)
            layer.fill('#FFF7E6', rect)
            pygame.draw.line(layer, '#9BAAC0', rect.topleft, (rect.right - 1, rect.top))
            pygame.draw.line(layer, '#D9DFE8', (rect.left, rect.bottom - 3), (rect.right - 1, rect.bottom - 3))
        dynamic = [page.rect for page in level.pages]
        runs = []
        for tile in level.tilemap.tiles_in('platforms', view):
            if tile in dynamic:
                continue
            if runs and runs[-1].top == tile.top and (runs[-1].right == tile.left):
                runs[-1].width += tile.w
            else:
                runs.append(tile.copy())
        for rect in runs:
            label=self.platform_text(level,rect.x) if level.level_id=='word' else 'andamio'
            self._paper(layer, rect.move(-ox, -oy), label)
        for page in level.pages:
            label = self.platform_text(level,page.origin.x) if level.level_id=='word' else 'grafico'
            self._paper(layer, page.rect.move(-ox, -oy), label)
            if level.level_id=='word':
                self.draw_page_fold(layer,page.rect.move(-ox,-oy),level.time+page.origin.x*.01,level.game.reduce_effects)
        self._objectives(layer,level,(ox,oy))
        for checkpoint in level.checkpoints:
            if level.level_id in ('word','excel'):continue
            rect = checkpoint.rect.move(-ox, -oy)
            layer.fill('#287C74' if checkpoint.active else '#185ABD', rect)
            layer.fill('#FFF7E6', rect.inflate(-4, -4))
            layer.fill('#185ABD', (rect.left + 4, rect.top + 9, 8, 5))
        for talker in level.talkers:
            rect = talker.rect.move(-ox, -oy)
            layer.fill('#185ABD', rect)
            layer.fill('#FFF7E6', rect.inflate(-2, -2))
            label = self.font.render('?', False, '#185ABD')
            layer.blit(label, label.get_rect(center=rect.center))
        for pickup in level.pickups:
            pickup.draw(layer, (ox, oy))
        boss = next(iter(level.bosses), None)
        for choice in level.choices:
            rect = choice.rect.move(-ox, -oy)
            layer.fill('#DCE7F4' if boss else '#B8DDC8', rect)
            pygame.draw.rect(layer, '#2F64AC', rect, 1)
            word = boss.OPTIONS[boss.round][choice.index] if boss else 'OK'
            if boss and boss.can_answer:
                pygame.draw.rect(layer, '#287C74', rect, 2)
            label = self.small.render(word, False, '#25364B')
            layer.blit(label, label.get_rect(center=rect.center))
        for exit in level.exits:
            rect = exit.rect.move(-ox, -oy)
            self._draw_exit(layer,rect,boss)
        for enemy in level.enemies:
            if isinstance(enemy,CorrectionStamp) and level.level_id=='word':
                self.draw_stamp(layer,enemy,(ox,oy),level.game.reduce_effects)
            elif isinstance(enemy, (CorrectionMark, CorrectionStamp)):
                enemy.draw(layer, (ox, oy))
        level.particles.draw(layer, (ox, oy), level.tilemap.solids_in(view))
        if level.game.debug['show_hitboxes']:
            level._draw_hitboxes(layer, (ox, oy))
        surface.blit(pygame.transform.scale(layer, size, self.overlay), (0, 0))
        if level.level_id in ('word','excel'):
            for checkpoint in level.checkpoints:
                if checkpoint.rect.inflate(70,40).colliderect(view):
                    rect = checkpoint.rect.move(-ox,-oy)
                    self.draw_review_point(surface,pygame.Rect(*(round(v*scale) for v in rect)),checkpoint,level,scale)
            for exit in level.exits:
                if level.level_id!='word':continue
                if exit.rect.inflate(96,48).colliderect(level.player.rect):
                    rect = exit.rect.move(-ox,-oy)
                    draw_exit_sign(surface,pygame.Rect(*(round(v*scale) for v in rect)),self.assets,scale,
                                   'El Autocorrector bloquea la salida' if boss else 'Volver al escritorio',not boss)
        if boss and view.inflate(100, 100).colliderect(boss.rect):
            self._boss(surface, boss, (ox, oy), scale)
        player = level.player
        alpha = PraderaArt._player_alpha(level)
        if alpha:
            image, pivot, height = character_frame(self.animations, player, level.game.reduce_effects, level.death_timer if level.dying else None)
            if alpha < 255:
                image = image.copy()
                image.set_alpha(alpha)
            draw_character(surface, (image, pivot, height), ((player.rect.centerx - ox) * scale, (player.rect.bottom - oy) * scale), 18 * scale, player.facing)
        if (sword := player.sword_rect()):
            PraderaArt._draw_sword_arc(surface, pygame.Rect(*(round(v * scale) for v in sword.move(-ox, -oy))), player.facing, scale)
        level._post_fx(surface)
        self._ui(surface, level, boss)

    def _ui(self, surface: pygame.Surface, level, boss):
        ui = pygame.Surface((480, 270), pygame.SRCALPHA)
        ui.fill('#185ABD', (0, 0, 480, 23))
        ui.blit(self.font.render('W   documento_sin_corregir.docx', False, '#FFFFFF'), (8, 6))
        ui.fill('#DCE7F4', (0, 23, 480, 16))
        ui.blit(self.small.render('Archivo  Inicio  Revisar', False, '#25364B'), (8, 25))
        hud = pygame.Surface((145, 29), pygame.SRCALPHA)
        hud.fill((24, 37, 54, 230))
        player = level.player
        level.hud.draw(hud, player.hp, level.fragments_collected, level.fragments_total, player.stability.value if player.glitch else None, player.glitch.label if player.glitch else None)
        ui.blit(hud, (6, 44))
        message = f'REVISIONES {len(level.revisions)}/3 / busca los sellos BORRAR' if getattr(level,'seals',()) else 'Sube a las paginas moviles y cruza los huecos'
        if boss and boss.active:
            message = f'ERRATAS {boss.max_hp - boss.hp}/{boss.max_hp} / {"Golpea la errata" if boss.can_answer else "Esquiva y espera"}'
        elif not boss:
            message = 'Documento liberado. Toma la salida'
        label = self.small.render(message, False, '#FFF7E6')
        box = label.get_rect(topright=(474, 46)).inflate(10, 6)
        ui.fill('#25364B', box)
        ui.blit(label, label.get_rect(center=box.center))
        if boss and boss.can_answer:
            remaining = max(0, min(1, boss.timer.remaining / boss.REVIEW))
            ui.fill('#287C74', (box.left, box.bottom, round(box.w * remaining), 3))
        if boss and boss.active and (boss.state in ('warn', 'cast')):
            warning = self.font.render('¡CORRECCION! Salta las marcas rojas', False, '#FFF7E6')
            box = warning.get_rect(center=(240, 94)).inflate(12, 8)
            ui.fill('#89384F', box)
            ui.blit(warning, warning.get_rect(center=box.center))
        if level.banner.active:
            label = self.font.render(level.banner_text, False, '#FFF7E6')
            box = label.get_rect(center=(240, 120)).inflate(12, 8)
            ui.fill('#25364B', box)
            ui.blit(label, label.get_rect(center=box.center))
        if level._talker_near():
            ui.blit(self.font.render('W / Arriba: leer', False, '#185ABD'), (180, 150))
        ui.fill('#DCE7F4', (0, 255, 480, 15))
        ui.blit(self.small.render('Espacio/A: salto | Abajo+salto: bajar | X/J: golpear', False, '#25364B'), (8, 258))
        surface.blit(pygame.transform.scale(ui, surface.get_size(), self.overlay), (0, 0))
