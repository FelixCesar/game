"""Presentación nativa con personajes originales y superficies propias de cada app."""
import math
import pygame

from general.entities.character_art import character_frame, draw_character
from niveles._02_castillo.enemigos.missing_guard import MissingGuard
from niveles._06_bloc.enemigos.loose_letter import LooseLetter
from niveles._01_pradera.enemigos.bat import Bat
from niveles._15_umbral.jefes.cursor_boss import CursorBoss
from niveles._13_whatsapp.jefes.family_group import FamilyGroup
from niveles._13_whatsapp.arte.family_group_art import FamilyGroupArt
from niveles._14_youtube.jefes.ghost_tab import GhostTab
from niveles._14_youtube.arte.ghost_tab_art import GhostTabArt
from niveles._02_castillo.arte.castle_art import CastleArt
from niveles._01_pradera.arte.pradera_terrain import PraderaTerrain
from niveles._05_escritorio.arte.cursor_art import CursorArt
from niveles._06_bloc.arte.letter_art import LetterArt
from niveles._01_pradera.arte.pradera_bat import BatArt
from general.world.campaign_maps import TITLES, OBJECTIVES
from general.world.act1_enemy_art import Act1EnemyArt
from general.world.act1_scenery import Act1Scenery
from general.world.checkpoint_art import draw_checkpoint, draw_exit_sign
from niveles._13_whatsapp.arte.chat_details import ChatDetails
from general.world.late_campaign_art import LateCampaignArt
from niveles._03_mazmorra.enemigos.seal_warden import SealWarden
from niveles._04_bastidores.enemigos.eraser_drone import EraserDrone

PALETTES = {
    'missing': ('#121426', '#7763AD', '#BBA7E5'),
    'sandbox': ('#161527', '#886C56', '#C7B18D'),
    'explorer': ('#121E30', '#AB823D', '#FFE1A0'),
    'whatsapp': ('#0C2426', '#197766', '#8CE9BC'),
    'youtube': ('#211B27', '#9F3553', '#FFADB2'),
    'root': ('#101626', '#7D365F', '#FF91C1'),
}


class CampaignArt:
    def __init__(self, assets, character):
        self.castle = CastleArt(assets, character)
        self.cursor = CursorArt(assets)
        self.bat = BatArt(assets)
        self.family = FamilyGroupArt(assets)
        self.ghost_tab = GhostTabArt(assets)
        self.letters = {}
        self.assets = assets
        self.backgrounds = {}
        self.act1_enemies = None
        self.act1_scenery = None
        self.chat_details = ChatDetails(assets)
        self.late_details = LateCampaignArt(assets)
        self.backstage_terrain = PraderaTerrain(assets)
        atlas = assets.image('art/campaign/fondos_atlas_v1.png')
        width, height = atlas.get_size()
        self.background_frames = {}
        for index, name in enumerate(PALETTES):
            col, row = index % 2, index//2
            box = pygame.Rect(round(col*width/2), round(row*height/3),
                              round((col+1)*width/2)-round(col*width/2),
                              round((row+1)*height/3)-round(row*height/3))
            self.background_frames[name] = atlas.subsurface(box)
        self.background_frames['sandbox'] = assets.image('art/campaign/bastidores_v1.png')

    def label(self, surface, text, pos, scale, color='#E5EAF7', size=10):
        font = self.assets.font(None, max(10, round(size*scale)))
        surface.blit(font.render(text, False, color), pos)

    def draw_seal(self,surface,dest,index,level,scale):
        done = index<level.stage
        active = index==level.stage and level.echo is not None
        color = '#8FE2DE' if done or active else '#E7C889' if index==level.stage else '#88839C'
        stone = dest.inflate(round(8*scale),round(4*scale))
        pygame.draw.rect(surface,'#252B43',stone.move(0,round(2*scale)))
        pygame.draw.rect(surface,'#514C68',stone,border_radius=max(1,round(2*scale)))
        pygame.draw.line(surface,'#77718B',stone.topleft,stone.topright,max(1,round(scale)))
        center = dest.center
        points = ((center[0],dest.top),(dest.right,center[1]),(center[0],dest.bottom),(dest.left,center[1]))
        pygame.draw.polygon(surface,color,points,max(1,round(scale)))
        if done:
            pygame.draw.lines(surface,color,False,[(dest.left+dest.w*.25,center[1]),(center[0],dest.bottom-dest.h*.25),(dest.right-dest.w*.2,dest.top+dest.h*.25)],max(1,round(scale)))
        elif active:
            remaining = max(0,min(1,(level.echo[1]-level.time)/level.ECO_TIEMPO))
            ring = stone.inflate(round(7*scale),round(7*scale))
            pygame.draw.arc(surface,color,ring,math.pi/2,math.pi/2+remaining*math.tau,max(1,round(scale)))
            if not level.game.reduce_effects:
                for i in range(3):
                    angle = level.time*2+i*math.tau/3
                    point = (round(center[0]+math.cos(angle)*ring.w/2),round(center[1]+math.sin(angle)*ring.h/2))
                    pygame.draw.circle(surface,color,point,max(1,round(scale)))
        burst = level.seal_bursts.get(index)
        if burst is not None and not level.game.reduce_effects:
            progress = (level.time-burst)/.65
            if 0<=progress<1:
                for i in range(6):
                    angle = i*math.tau/6
                    radius = (8+progress*14)*scale
                    point = (round(center[0]+math.cos(angle)*radius),round(center[1]+math.sin(angle)*radius))
                    pygame.draw.circle(surface,color,point,max(1,round((1-progress)*2*scale)))
        text = 'Abierto' if done else 'Cruza el sello' if active else 'W: eco' if index==level.stage else 'Pendiente'
        self.label(surface,text,(dest.x-5*scale,dest.top-17*scale),scale,color,9)

    draw_checkpoint = staticmethod(draw_checkpoint)

    def draw_folder(self,surface,rect,name,done,selected,time,reduced,scale,shortcut=False):
        stroke=max(1,round(scale))
        color='#6FAF9B' if done else '#8B795A' if shortcut else '#C69B50'
        tab=pygame.Rect(rect.x+2*scale,rect.y-4*scale,rect.w*.45,6*scale)
        pygame.draw.rect(surface,'#6D583D',rect.move(0,2*scale))
        pygame.draw.rect(surface,color,tab)
        pygame.draw.rect(surface,'#7E6845',rect)
        if selected or done:
            pygame.draw.rect(surface,'#D6DCCB',rect.inflate(-4*scale,-4*scale))
        opening=(2 if reduced else 2+math.sin(time*1.8))*scale if selected and not done else 3*scale if done else 0
        points=[(rect.left,rect.top+5*scale+opening),(rect.right,rect.top+5*scale+opening),rect.bottomright,rect.bottomleft]
        pygame.draw.polygon(surface,color,points)
        pygame.draw.lines(surface,'#E2C783',False,points[:2],stroke)
        if selected:pygame.draw.rect(surface,'#A6D4D7',rect.inflate(4*scale,4*scale),stroke)
        if done:
            pygame.draw.lines(surface,'#D5F2E8',False,[(rect.centerx-4*scale,rect.centery),(rect.centerx-scale,rect.centery+3*scale),(rect.centerx+5*scale,rect.centery-4*scale)],stroke)
        if shortcut:
            corner=pygame.Rect(rect.left,rect.bottom-8*scale,10*scale,8*scale)
            pygame.draw.rect(surface,'#D8D8CA',corner)
            pygame.draw.lines(surface,'#405C71',False,[(corner.left+2*scale,corner.bottom-2*scale),(corner.left+2*scale,corner.top+2*scale),(corner.right-2*scale,corner.top+2*scale)],stroke)
        if name:self.label(surface,name,(rect.x-2*scale,rect.top-17*scale),scale,'#D9DFC9' if done else '#FFE1A0',9)

    def draw_breadcrumbs(self,surface,level,scale):
        surface.fill('#14273A',(0,round(23*scale),surface.get_width(),round(18*scale)))
        x=10*scale
        font=self.assets.font(None,max(10,round(8*scale)))
        route=OBJECTIVES['explorer'][:min(level.stage+1,4)]
        for index,name in enumerate(route):
            color='#8CE9BC' if index<level.stage else '#FFE1A0'
            label=font.render(name,False,color)
            surface.blit(label,(round(x),round(26*scale)));x+=label.get_width()+4*scale
            if index<len(route)-1:
                arrow=font.render('>',False,'#91A4B4');surface.blit(arrow,(round(x),round(26*scale)));x+=arrow.get_width()+4*scale

    def draw(self, surface, level):
        scale = surface.get_width()/480
        offset = level.camera.offset
        bg, accent, light = PALETTES[level.level_id]
        surface.fill(bg)
        def project(rect):
            return pygame.Rect(round((rect.x-offset[0])*scale), round((rect.y-offset[1])*scale),
                               max(1, round(rect.w*scale)), max(1, round(rect.h*scale)))
        view = pygame.Rect(*offset, 480, 270)
        castle = level.level_id == 'missing'
        key = level.level_id, surface.get_size()
        if key not in self.backgrounds:
            source = self.background_frames[level.level_id]
            ratio = max(surface.get_width()/source.get_width(), surface.get_height()/source.get_height())
            self.backgrounds[key] = pygame.transform.scale(source, (round(source.get_width()*ratio), round(source.get_height()*ratio)))
        background = self.backgrounds[key]
        travel = min(1, max(0, offset[0]/max(1, level.tilemap.width-480)))
        surface.blit(background, (-round((background.get_width()-surface.get_width())*travel), 0))
        if level.level_id in ('missing','sandbox'):
            if self.act1_scenery is None:self.act1_scenery = Act1Scenery(self.assets)
            self.act1_scenery.draw(surface,level.level_id,offset,level.tilemap.width,
                                  level.time,level.game.reduce_effects)
        for kind in ('solid', 'platforms', 'glitch_walls'):
            tiles = level.tilemap.tiles_in(kind, view)
            if kind == 'platforms':
                runs = []
                for tile in tiles:
                    if runs and runs[-1].y == tile.y and runs[-1].right == tile.left:
                        runs[-1].w += tile.w
                    else:
                        runs.append(tile.copy())
                tiles = runs
            for tile in tiles:
                dest = project(tile)
                if castle:
                    self.castle.draw_tile(surface, kind, dest)
                elif level.level_id=='sandbox' and kind in ('solid','platforms'):
                    if kind=='platforms':self.backstage_terrain.draw(surface,'wood',dest,scale)
                    else:self.backstage_terrain._tile(surface,'wood',dest,max(1,round(16*scale)),max(1,round(64*scale)))
                elif kind == 'solid':
                    pygame.draw.rect(surface, '#213348', dest)
                    pygame.draw.line(surface, accent, dest.topleft, dest.topright, max(1, round(scale)))
                elif kind == 'platforms':
                    pygame.draw.rect(surface, '#0D1E2D', dest.move(0, round(2*scale)), border_radius=max(1, round(3*scale)))
                    pygame.draw.rect(surface, accent, dest, border_radius=max(1, round(3*scale)))
                    pygame.draw.line(surface, light, (dest.x+3*scale, dest.y), (dest.right-3*scale, dest.y), max(1, round(scale)))
                    if level.level_id == 'explorer':
                        tab = pygame.Rect(dest.x+5*scale, dest.y-4*scale, min(dest.w/3, 22*scale), 4*scale)
                        pygame.draw.rect(surface, light, tab, border_radius=max(1, round(scale)))
                    elif level.level_id == 'whatsapp':
                        pygame.draw.polygon(surface, accent, (dest.bottomleft, (dest.x+7*scale, dest.bottom), (dest.x, dest.bottom+5*scale)))
                    elif level.level_id == 'youtube':
                        pygame.draw.rect(surface, '#E4475F', (dest.x+4*scale, dest.bottom-4*scale, dest.w*.7, 2*scale))
                else:
                    pygame.draw.rect(surface, '#854C98', dest)
                    pygame.draw.rect(surface, '#8FE6EF', dest, max(1, round(scale)))
        for tile in level.tilemap.tiles_in('hazards', view):
            self.castle.spikes.draw(surface, project(tile))
        if level.level_id=='sandbox':level._draw_supports(surface,scale,offset)
        if level.level_id in ('whatsapp', 'youtube') and not (level.level_id in ('whatsapp', 'youtube') and any(b.active for b in level.bosses)):
            for lane in level.signal_lanes:
                if lane.colliderect(view):
                    dest = project(lane)
                    color = '#F96D85' if level.pulse_phase == 'active' else '#F2CD83' if level.pulse_phase == 'warn' else '#25564E'
                    pygame.draw.rect(surface, color, dest, 0 if level.pulse_phase == 'active' else max(1, round(scale)))
        for index, node in enumerate(level.nodes):
            if not node.rect.inflate(160, 80).colliderect(view):
                continue
            done = index < level.stage
            dest = project(node.rect)
            if level.level_id == 'missing':
                self.draw_seal(surface,dest,index,level,scale)
                continue
            if level.level_id=='explorer':
                selected=index==level.stage and node.rect.inflate(52,36).colliderect(level.player.rect)
                folder=dest.inflate(round(16*scale),round(8*scale))
                self.draw_folder(surface,folder,OBJECTIVES['explorer'][index],done,selected,level.time,level.game.reduce_effects,scale)
                if selected:self.label(surface,'W: abrir',(folder.x,folder.bottom+3*scale),scale,'#A6D4D7',8)
                decoy=project(node.rect.move(-72,48)).inflate(round(8*scale),round(4*scale))
                self.draw_folder(surface,decoy,'Acceso directo',False,False,level.time,level.game.reduce_effects,scale,True)
                continue
            if level.level_id=='whatsapp':
                self.chat_details.draw_message(surface,dest,index,level,scale)
                continue
            if level.level_id in ('youtube','root'):
                self.late_details.draw_node(surface,dest,index,level,scale)
        layer = pygame.Surface((480, 270), pygame.SRCALPHA)
        entities = level.pickups
        for entity in entities:
            entity.draw(layer, offset)
        level.particles.draw(layer, offset)
        surface.blit(pygame.transform.scale(layer, surface.get_size()), (0, 0))
        if level.checkpoints:
            for checkpoint in level.checkpoints:
                if checkpoint.rect.inflate(80,80).colliderect(view):
                    if level.level_id=='explorer':
                        rect=project(checkpoint.rect)
                        near=checkpoint.rect.inflate(64,32).colliderect(level.player.rect)
                        name=('Reaparición activa' if checkpoint.active else 'Punto de reaparición') if near else ''
                        self.draw_folder(surface,rect,name,checkpoint.active,False,level.time,True,scale)
                    elif level.level_id=='whatsapp':self.chat_details.draw_checkpoint(surface,project(checkpoint.rect),checkpoint,level,scale)
                    elif level.level_id in ('youtube','root'):self.late_details.draw_checkpoint(surface,project(checkpoint.rect),checkpoint,level,scale)
                    else:self.draw_checkpoint(surface,project(checkpoint.rect),checkpoint,level,scale)
        for enemy,remaining in level.act1_defeats:
            if not enemy.rect.inflate(120,120).colliderect(view):continue
            if self.act1_enemies is None:self.act1_enemies = Act1EnemyArt(self.assets)
            self.act1_enemies.draw_defeat(surface,enemy,1-remaining/level.ACT1_DEFEAT_TIME,
                                        offset,scale,level.game.reduce_effects)
        for enemy in level.enemies:
            if not enemy.rect.inflate(120, 120).colliderect(view):
                continue
            if isinstance(enemy,(SealWarden,EraserDrone)):
                if self.act1_enemies is None:self.act1_enemies = Act1EnemyArt(self.assets)
                self.act1_enemies.draw(surface,enemy,offset,scale,level.game.reduce_effects)
            elif isinstance(enemy, MissingGuard):
                self.castle.enemies.draw(surface, enemy, level.player, offset, scale, level.game.reduce_effects)
            elif isinstance(enemy, LooseLetter):
                if enemy.glyph not in self.letters:
                    self.letters[enemy.glyph] = LetterArt(self.assets, enemy.glyph)
                art = self.letters[enemy.glyph]
                art.draw(surface, enemy.rect.move(-offset[0], -offset[1]), art.pose(enemy, level.game.reduce_effects), scale)
            elif isinstance(enemy, CursorBoss):
                if enemy.active:
                    self.cursor.draw(surface, enemy.rect.move(-offset[0], -offset[1]), level.player,
                                     level.time, enemy.state == 'warn', level.game.reduce_effects, scale)
                    if enemy.state in ('warn','attack'):
                        color = '#FF627B' if enemy.state == 'attack' else '#FFD18A'
                        pygame.draw.rect(surface, color, project(enemy.target), max(1, round(scale)))
                        self.label(surface, 'CLIC' if enemy.phase == 1 else 'ARRASTRAR' if enemy.phase == 2 else 'SELECCIÓN',
                                   (max(4, project(enemy.target).x), 85*scale), scale, color)
                    else:self.late_details.draw_recovery(surface,enemy,offset,scale)
            elif isinstance(enemy, FamilyGroup):
                self.family.draw(surface, enemy, offset, scale, level.time, level.game.reduce_effects)
            elif isinstance(enemy, GhostTab):
                self.ghost_tab.draw(surface, enemy, offset, scale, level.time, level.game.reduce_effects)
            elif isinstance(enemy, Bat):
                self.bat.draw(surface, enemy, offset, scale, level.player.dead)
        if level.level_id == 'whatsapp' and level.bosses and level.bosses[0].active:
            boss = level.bosses[0]
            console = project(level.FAMILY_CONSOLE)
            pygame.draw.rect(surface, '#163F3D', console, border_radius=round(2*scale))
            pygame.draw.rect(surface, '#87E7C7', console, max(1, round(scale)), border_radius=round(2*scale))
            self.label(surface, 'ORIGINAL / W' if boss.original_ready else 'Espera al original',
                       (console.x-15*scale, console.y-13*scale), scale, '#8CE9BC', 9)
        if level.level_id == 'youtube' and level.bosses and level.bosses[0].active:
            console = project(level.TAB_CONSOLE)
            pygame.draw.rect(surface, '#3B2948', console, border_radius=round(2*scale))
            pygame.draw.rect(surface, '#EF9AB8', console, max(1, round(scale)), border_radius=round(2*scale))
            self.label(surface, 'SILENCIAR / W', (console.x-15*scale, console.y-13*scale), scale, '#EFBCD3', 9)
        frame = character_frame(self.castle.animations, level.player, level.game.reduce_effects, level.death_timer)
        feet = ((level.player.rect.centerx-offset[0])*scale, (level.player.rect.bottom-offset[1])*scale)
        if level.echo:
            echo_rect = level.echo[0]
            idle_frames,idle_height = self.castle.animations['idle']
            idle_image,idle_pivot = idle_frames[0 if level.game.reduce_effects else int(level.time*4)%len(idle_frames)]
            ghost = pygame.Surface((round(40*scale),round(32*scale)), pygame.SRCALPHA)
            draw_character(ghost, (idle_image,idle_pivot,idle_height), (20*scale,32*scale), 18*scale)
            ghost.set_alpha(round(100*min(1,max(0,(level.echo[1]-level.time)/.6))))
            surface.blit(ghost, ((echo_rect.centerx-offset[0]-20)*scale,(echo_rect.bottom-offset[1]-32)*scale))
        draw_character(surface, frame, feet, 18*scale, level.player.facing)
        exit_rect = project(level.exits[0].rect)
        if level.level_id=='sandbox':
            pygame.draw.line(surface,'#8FE2E8',exit_rect.midtop,exit_rect.midbottom,max(1,round(scale)))
            self.label(surface,'Sal del decorado',(exit_rect.x-25*scale,exit_rect.y-14*scale),scale,light,9)
            pygame.draw.lines(surface,'#8FE2E8',False,[(exit_rect.centerx-5*scale,exit_rect.centery-5*scale),
                              (exit_rect.centerx+2*scale,exit_rect.centery),(exit_rect.centerx-5*scale,exit_rect.centery+5*scale)],max(1,round(scale)))
        elif level.level_id=='missing':
            pygame.draw.rect(surface,'#282435',exit_rect,border_radius=round(12*scale))
            pygame.draw.rect(surface,'#80738D',exit_rect,max(2,round(4*scale)),border_radius=round(12*scale))
            inside = exit_rect.inflate(-9*scale,-9*scale)
            pygame.draw.rect(surface,'#9CCFC2' if level.word_done else '#57423F',inside,border_radius=round(8*scale))
            if level.word_done:
                pygame.draw.polygon(surface,'#57423F',(inside.topleft,(inside.left+inside.w*.25,inside.top+4*scale),
                                    (inside.left+inside.w*.25,inside.bottom-4*scale),inside.bottomleft))
            for index in range(1,4):
                if level.word_done:break
                x = inside.x+inside.w*index/4
                pygame.draw.line(surface,'#8A6C50',(x,inside.y+5*scale),(x,inside.bottom),max(1,round(scale)))
            if not level.word_done:
                pygame.draw.circle(surface,'#DFBE72',(round(inside.right-4*scale),round(inside.centery+5*scale)),max(1,round(2*scale)))
            self.label(surface,'Hacia Bastidores' if level.word_done else 'Libera los tres sellos',
                       (exit_rect.x-28*scale,exit_rect.y-14*scale),scale,light,9)
        else:
            pygame.draw.rect(surface, '#16283E', exit_rect, border_radius=round(5*scale))
            pygame.draw.rect(surface, '#80E2BE' if level.word_done else '#AF7591', exit_rect,
                             max(2, round(2*scale)), border_radius=round(5*scale))
            if level.level_id=='whatsapp':
                title='Volver al escritorio' if level.word_done else 'Lee los cuatro originales' if level.stage<len(level.nodes) else 'El Grupo Familiar bloquea la salida'
                draw_exit_sign(surface,exit_rect,self.assets,scale,title,level.word_done)
            elif level.level_id in ('youtube','root'):
                if level.level_id=='youtube':
                    title='Volver al escritorio' if level.word_done else 'Completa el recorrido' if level.stage<len(level.nodes) else 'Silencia la Pestaña Fantasma'
                else:title='Ver el final' if level.word_done else 'Revoca los tres permisos' if level.stage<len(level.nodes) else 'Cursor bloquea la salida'
                draw_exit_sign(surface,exit_rect,self.assets,scale,title,level.word_done)
            elif level.level_id=='explorer':
                draw_exit_sign(surface,exit_rect,self.assets,scale,'Volver al escritorio' if level.word_done else 'Completa la ruta',level.word_done)
            else:self.label(surface, 'SALIR' if level.word_done else 'CERRADO', (exit_rect.x, exit_rect.y-14*scale), scale, light, 9)
        # Paneles informativos a resolución final, fuera de las zonas de salto.
        surface.fill('#0C1322', (0, 0, surface.get_width(), round(57*scale)))
        self.label(surface, TITLES[level.level_id], (10*scale, 6*scale), scale, light, 13)
        objective = OBJECTIVES[level.level_id][min(level.stage, 3)] if not level.word_done else 'Salida abierta: continúa a la derecha'
        self.label(surface, objective, (10*scale, 25*scale), scale, '#EDF2F8', 10)
        if level.level_id=='explorer':self.draw_breadcrumbs(surface,level,scale)
        extra = f'{level.stage}/{len(level.nodes)} sellos' if level.level_id=='missing' else f'{level.stage}/{len(level.nodes)} pruebas'
        if level.level_id=='explorer':extra=f'{level.stage}/{len(level.nodes)} carpetas'
        if level.level_id=='whatsapp':extra=f'{level.stage}/{len(level.nodes)} mensajes verificados'
        if level.level_id=='youtube':extra=f'{level.stage}/{len(level.nodes)} secuencias'
        if level.level_id=='root':extra=f'{level.stage}/{len(level.nodes)} permisos revocados'
        if level.level_id == 'youtube':
            extra += f' / Q-E pestaña {level.active_tab+1}'
        if level.level_id == 'missing' and level.echo:
            extra += f' / eco {max(0, level.echo[1]-level.time):.1f}s'
        if level.level_id == 'whatsapp' and level.read_progress:
            extra += f' / leído {min(100, round(level.read_progress/level.READ_TIME*100))}%'
        if level.level_id == 'whatsapp' and level.bosses and level.bosses[0].active:
            boss = level.bosses[0]
            objective = 'Esquiva; W en ORIGINAL; espada al verificar'
            # La instrucción de combate sustituye la del cuarto mensaje.
            surface.fill('#0C1322', (0, round(23*scale), surface.get_width(), round(17*scale)))
            self.label(surface, objective, (10*scale, 25*scale), scale, '#EDF2F8', 10)
            extra = f'Grupo Familiar {boss.hp}/{boss.max_hp} / verificar {min(100, round(level.family_read/level.VERIFY_TIME*100))}%'
        if level.level_id == 'youtube' and level.bosses and level.bosses[0].active:
            boss = level.bosses[0]
            surface.fill('#0C1322', (0, round(23*scale), surface.get_width(), round(17*scale)))
            self.label(surface, 'Esquiva; Q/E elige; W silencia; espada', (10*scale, 25*scale), scale, '#EDF2F8', 10)
            extra = f'Fantasma {boss.hp}/{boss.max_hp} / elegida {level.active_tab+1} / suena {boss.audible_tab+1}'
        self.label(surface, extra, (10*scale, 41*scale), scale, light, 9)
        hearts = ' / '.join(('VIDA '+str(level.player.hp), 'C: Clip', 'Esc: pausa'))
        self.label(surface, hearts, (280*scale, 8*scale), scale, '#D1DEE7', 9)
        if level.level_id == 'root' and level.bosses and level.bosses[0].active:
            boss = level.bosses[0]
            self.label(surface, f'Cursor {boss.hp}/{boss.max_hp} / reinicio {max(0, round(level.UPDATE_LIMIT-level.update_clock))}s',
                       (280*scale, 28*scale), scale, '#FF9DB9', 9)
        if level.banner.active:
            text = self.assets.font(None, 12).render(level.banner_text, False, '#FFE4A1')
            strip = pygame.Surface((480, 20), pygame.SRCALPHA)
            strip.fill((10, 17, 30, 230))
            strip.blit(text, text.get_rect(center=(240, 10)))
            surface.blit(pygame.transform.scale(strip, (surface.get_width(), round(20*scale))),
                         (0, surface.get_height()-round(20*scale)))
