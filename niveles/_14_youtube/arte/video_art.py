"""Estudio, fábrica de anuncios y habitación original; arquitectura ilustrada de D08."""
import pygame
from general.entities.character_art import CHARACTER_STATES,animation_frames,character_frame,draw_character
from niveles._14_youtube.mapas.video_map import TABS,FLAGS,ANCHORS,PAD_POINTS,GOALS
from general.world.tilemap import Tilemap
from niveles._01_pradera.arte.pradera_art import PraderaArt
from niveles._14_youtube.arte.video_enemy_art import VideoEnemyArt
from niveles._14_youtube.enemigos.buffer import Buffer
from niveles._14_youtube.enemigos.intrusive_window import IntrusiveWindow


class VideoArt:
    SOURCES=('art/youtube/fondos_v1.png','art/youtube/modulos_v1.png',
             VideoEnemyArt.SOURCE,'art/cinematicas/habitacion_fuente_v1.png')

    def __init__(self,assets,character):
        self.assets=assets
        self.animations={state:animation_frames(assets,character,state) for state in CHARACTER_STATES}
        atlas=assets.image(self.SOURCES[0]);w,h=atlas.get_size()
        self.room=assets.image(self.SOURCES[3])
        self.backgrounds={'archivo':atlas.subsurface((0,0,w,h//2)),
                          'anuncio':atlas.subsurface((0,h//2,w,h-h//2)),
                          'directo':self.room}
        source=assets.image(self.SOURCES[1])
        # Contornos reales: los márgenes de la hoja no coinciden exactamente con sus celdas.
        boxes=((20,250,498,150),(538,242,520,195),(1105,38,336,400),
               (74,528,298,430),(478,560,344,398),(920,530,596,430))
        self.props=[]
        for box in boxes:
            cell=source.subsurface(box);bounds=cell.get_bounding_rect(min_alpha=190)
            if not bounds.w:raise ValueError('Módulo de vídeo vacío')
            self.props.append(cell.subsurface(bounds))
        block=self.props[0]
        self.props.append(block.subsurface((block.get_width()//3,block.get_height()//3,32,48)))
        self.enemy_art=VideoEnemyArt(assets)
        self.scaled={};self.backdrops={};self.size=None
        self.particle_layer=pygame.Surface((480,270),pygame.SRCALPHA)

    def sprite(self,surface,index,dest):
        if not dest.colliderect(surface.get_rect()):return
        key=('prop',index,dest.size)
        if key not in self.scaled:self.scaled[key]=pygame.transform.scale(self.props[index],dest.size)
        surface.blit(self.scaled[key],dest)

    def backdrop(self,surface,level):
        if self.size!=surface.get_size():
            self.size=surface.get_size();self.scaled.clear();self.backdrops.clear()
        if level.tab not in self.backdrops:
            source=self.backgrounds[level.tab]
            factor=1.45 if level.tab=='anuncio' else 1.16
            height=round(surface.get_height()*factor)
            width=round(source.get_width()*height/source.get_height())
            image=pygame.transform.scale(source,(width,height))
            image.fill((170,184,198),special_flags=pygame.BLEND_RGB_MULT)
            self.backdrops[level.tab]=image
        image=self.backdrops[level.tab];ox,oy=level.camera.offset
        px=0 if level.game.reduce_effects else ox/max(1,level.tilemap.width-480)
        py=.5 if level.game.reduce_effects else oy/max(1,level.tilemap.height-270)
        surface.blit(image,(-round((image.get_width()-surface.get_width())*px),
                            -round((image.get_height()-surface.get_height())*py)))

    def platform(self,surface,rect,project,scale,index=0):
        old=surface.get_clip()
        for x in range(rect.left,rect.right,96):
            piece=pygame.Rect(x,rect.top,min(96,rect.right-x),30 if index else 26)
            dest=project(piece);surface.set_clip(old.clip(dest))
            self.sprite(surface,index,pygame.Rect(dest.x,dest.y,round(96*scale),dest.h))
        surface.set_clip(old)

    def text(self,surface,text,pos,scale,color='#DFE9EB',size=10):
        image=self.assets.font(None,max(10,round(size*scale))).render(text,False,color)
        surface.blit(image,(round(pos[0]),round(pos[1])))

    def draw(self,surface,level):
        scale=surface.get_width()/480;ox,oy=level.camera.offset
        view=pygame.Rect(ox,oy,480,270)
        def project(rect):return pygame.Rect(*(round(v*scale) for v in rect.move(-ox,-oy)))
        self.backdrop(surface,level)
        for layer in ('solid','platforms'):
            runs=[]
            for rect in Tilemap.tiles_in(level.tilemap,layer,view):
                if layer=='solid' and rect.x in (0,level.tilemap.width-16):
                    self.sprite(surface,6,project(rect));continue
                if runs and runs[-1].top==rect.top and runs[-1].right==rect.left:runs[-1].w+=rect.w
                else:runs.append(rect.copy())
            for rect in runs:self.platform(surface,rect,project,scale)
        for platform in level.tilemap.moving:
            a=project(platform.start).center
            end=platform.start.move(round(platform.delta.x),round(platform.delta.y))
            pygame.draw.line(surface,'#A58B65',a,project(end).center,max(1,round(scale)))
            dest=project(platform.rect)
            color='#8FF0DD' if level.playback.paused else '#E3B971'
            self.platform(surface,platform.rect,project,scale,1)
            pygame.draw.line(surface,color,dest.topleft,dest.topright,max(1,round(2*scale)))
            if platform.rect.inflate(0,40).colliderect(view):self.text(surface,'VÍDEO',(dest.x,dest.y-12*scale),scale,color,8)
        for x,y in PAD_POINTS[level.tab]:
            rect=pygame.Rect(x-56,y,112,4)
            if rect.colliderect(view):
                dest=project(rect);surface.fill('#77CBA8',dest)
                if not any(abs(x-44-ax)<24 and y==ay for ax,ay in ANCHORS[level.tab].values()):
                    visual=pygame.Rect(0,0,16,24);visual.midbottom=(x-44,y)
                    self.sprite(surface,3,project(visual))
        for x,y in ANCHORS[level.tab].values():
            rect=pygame.Rect(x-16,y-44,32,44)
            if rect.colliderect(view):
                dest=project(rect);self.sprite(surface,2,dest)
                self.text(surface,'Salida sellada' if level.in_video_arena else 'W: pestaña',(dest.x-16*scale,dest.y-12*scale),scale,size=8)
        rect=GOALS[level.tab]
        if rect.colliderect(view):
            visual=pygame.Rect(0,0,48 if level.tab=='directo' else 30,40)
            visual.midbottom=rect.midbottom;dest=project(visual)
            self.sprite(surface,5 if level.tab=='directo' else 4,dest)
            if level.tab=='directo':
                inner=pygame.Rect(dest.x+round(dest.w*.11),dest.y+round(dest.h*.32),round(dest.w*.78),round(dest.h*.47))
                key=('feed',inner.size)
                if key not in self.scaled:self.scaled[key]=pygame.transform.scale(self.room,inner.size)
                surface.blit(self.scaled[key],inner)
            if not level.in_video_arena:
                self.text(surface,{'archivo':'Recuerdo','anuncio':'Cortar montaje','directo':'Localizar monitor'}[level.tab],(dest.x-20*scale,dest.y-14*scale),scale,size=9)
        for enemy in level.enemies:
            if enemy is level.ghost:
                dest=project(enemy.rect)
                pose={'warn':3,'attack':4,'listen':2,'muted':6}[enemy.state]
                if enemy.state=='listen' and not level.game.reduce_effects:pose=(1,2)[int(enemy.clock*5)%2]
                self.enemy_art.pose(surface,1,pose,dest.midbottom,48*scale,1)
                for i in range(3):
                    tab=pygame.Rect(dest.x+i*12*scale,dest.y-15*scale,11*scale,5*scale)
                    surface.fill('#FFE3A2' if enemy.state=='listen' and i==enemy.audible_tab else '#71567F',tab)
                if enemy.state in ('warn','attack'):
                    target=project(enemy.target)
                    pygame.draw.rect(surface,'#FF627E' if enemy.state=='attack' else '#FFD994',target,max(1,round(2*scale)))
            if isinstance(enemy,(Buffer,IntrusiveWindow)) and enemy.rect.inflate(40,40).colliderect(view):
                self.enemy_art.draw(surface,enemy,(ox,oy),scale,level.game.reduce_effects,level.playback.paused)
                if isinstance(enemy,IntrusiveWindow) and enemy.state!='hidden':
                    dest=project(enemy.rect)
                    self.text(surface,'INTERFAZ',(dest.x,dest.y-14*scale),scale,'#E8B07E',8)
        for kind,rect,remaining,facing in level.video_defeats:
            if rect.inflate(30,30).colliderect(view):
                self.enemy_art.pose(surface,kind,7,((rect.centerx-ox)*scale,(rect.bottom-oy)*scale),
                    self.enemy_art.HEIGHTS[kind]*scale,facing,round(255*min(1,remaining/.4)))
        self.particle_layer.fill((0,0,0,0));level.particles.draw(self.particle_layer,(ox,oy))
        surface.blit(pygame.transform.scale(self.particle_layer,surface.get_size()),(0,0))
        alpha=PraderaArt._player_alpha(level)
        if alpha:
            frame=character_frame(self.animations,level.player,level.game.reduce_effects,level.death_timer)
            if alpha<255:
                image,pivot,reference=frame;image=image.copy();image.set_alpha(alpha);frame=(image,pivot,reference)
            draw_character(surface,frame,((level.player.rect.centerx-ox)*scale,
                (level.player.rect.bottom-oy)*scale),18*scale,level.player.facing)
        if sword:=level.player.sword_rect():PraderaArt._draw_sword_arc(surface,project(sword),level.player.facing,scale)
        level._post_fx(surface)
        surface.fill('#0B1421',(0,0,surface.get_width(),round(46*scale)))
        self.text(surface,'YOUTUBE / '+level.tab.upper(),(10*scale,5*scale),scale,size=13)
        label=' · '.join(('['+name.upper()+']' if name==level.tab else name) for name in TABS)
        self.text(surface,label,(10*scale,24*scale),scale,'#A9BEC9',9)
        self.text(surface,('PAUSA VÍDEO' if level.playback.paused else 'REPRODUCIENDO')+f' · {level.playback.time:05.1f}',(300*scale,6*scale),scale,'#91E6CE',9)
        bar=pygame.Rect(round(306*scale),round(27*scale),round(155*scale),round(6*scale))
        surface.fill('#304655',bar);fill=bar.copy();fill.w=round(bar.w*level.playback.reserve/level.playback.CAPACITY)
        surface.fill('#91E6CE',fill)
        surface.fill('#0B1421',(0,surface.get_height()-round(28*scale),surface.get_width(),round(28*scale)))
        nearby=[enemy for enemy in level.enemies if enemy.rect.inflate(130,70).colliderect(level.player.rect)]
        hint='T / View: vídeo · W: capturar/pestaña · X / J: espada · Esc: pausa'
        if any(isinstance(e,IntrusiveWindow) and e.state!='hidden' for e in nearby):
            hint='La ventana es de INTERFAZ: T no la detiene. ¡Sal de su aviso!'
        elif any(isinstance(e,Buffer) for e in nearby):hint='Buffer pertenece al VÍDEO: T lo detiene · X / J: espada'
        self.text(surface,level.banner_text if level.banner.active else hint,(8*scale,244*scale),scale,size=9)
        self.text(surface,'Reserva: 3 s · recarga sobre marcas verdes'+f' · Vida {level.player.hp}',(8*scale,260*scale),scale,'#9EBDB6',8)
        if level.in_video_arena:
            boss=level.ghost
            surface.fill('#0B1421',(0,round(20*scale),surface.get_width(),round(26*scale)))
            for i,name in enumerate(('Archivo','Anuncio','Directo')):
                active=boss.state=='listen' and i==boss.audible_tab
                label=('> ' if i==level.selected_signal else '  ')+name+(' )))' if active else '')
                self.text(surface,label,((20+i*145)*scale,28*scale),scale,
                          '#FFE3A2' if active else '#91E6CE' if i==level.selected_signal else '#A9BEC9',10)
            self.text(surface,f'PESTAÑA FANTASMA {max(0,boss.hp)} / {boss.max_hp}',(12*scale,52*scale),scale,'#EF9AB8',10)
            surface.fill('#0B1421',(0,round(240*scale),surface.get_width(),round(15*scale)))
            self.text(surface,'Q/E: señal · W: silenciar cuando emite · X/J: golpear',(8*scale,244*scale),scale,size=9)
