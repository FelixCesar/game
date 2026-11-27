"""Fondos originales por sala, módulos ilustrados y Recolector del Explorador."""
import pygame
from general.entities.character_art import CHARACTER_STATES,animation_frames,character_frame,draw_character
from niveles._12_explorador.enemigos.collector import Collector
from niveles._12_explorador.arte.collector_art import CollectorArt
from niveles._12_explorador.mapas.explorer_map import ROOM_DATA
from general.world.spike_art import SpikeArt
from niveles._01_pradera.arte.pradera_art import PraderaArt
from niveles._12_explorador.arte.indexador_art import IndexadorArt


class ExplorerArt:
    SOURCES=('art/explorador/fondos_v1.png','art/explorador/modulos_v1.png','art/explorador/recolector_v1.png',IndexadorArt.SOURCE)
    OBJECTIVES={
        'inicio':'Busca el registro dentro de Proyecto NULL. Puedes elegir ruta.',
        'documentos':'La carpeta Proyecto NULL está en el archivo superior.',
        'descargas':'Ruta alternativa: Proyecto NULL también conecta aquí.',
        'proyecto':'Sube a Versiones y conserva tu camino de regreso.',
        'versiones':'Busca el origen. Aquí se abrirá un atajo de regreso.',
        'origen':'Recupera tu procedencia en el pedestal del archivo.',
    }

    def __init__(self,assets,character):
        self.assets=assets
        atlas=assets.image(self.SOURCES[0]);w,h=atlas.get_size()
        if w<1000 or h<1000:raise ValueError('Fondos del Explorador incompletos')
        self.backgrounds={}
        for index,name in enumerate(ROOM_DATA):
            col,row=index%2,index//2
            box=pygame.Rect(round(col*w/2)+1,round(row*h/3)+1,
                            round((col+1)*w/2)-round(col*w/2)-2,round((row+1)*h/3)-round(row*h/3)-2)
            self.backgrounds[name]=atlas.subsurface(box)
        source=assets.image(self.SOURCES[1]);w,h=source.get_size()
        if not source.get_masks()[3]:raise ValueError('Falta transparencia en módulos del Explorador')
        self.prop_frames=[]
        for row in range(2):
            for col in range(3):
                cell=source.subsurface((round(col*w/3),round(row*h/2),round((col+1)*w/3)-round(col*w/3),round((row+1)*h/2)-round(row*h/2)))
                bounds=cell.get_bounding_rect(min_alpha=190)
                if not bounds.w:raise ValueError('Módulo vacío del Explorador')
                self.prop_frames.append(cell.subsurface(bounds))
        floor=self.prop_frames[3]
        self.prop_frames.append(floor.subsurface((floor.get_width()//2-floor.get_width()//28,
                                                 floor.get_height()//5,floor.get_width()//14,
                                                 floor.get_height()*3//5)))
        self.animations={state:animation_frames(assets,character,state) for state in CHARACTER_STATES}
        self.spikes=SpikeArt(assets)
        self.collector_art=CollectorArt(assets)
        self.indexador_art=IndexadorArt(assets)
        self.scaled={}
        self.size=None

    def text(self,surface,text,pos,scale,color='#E9DFC4',size=9):
        label=self.assets.font(None,max(10,round(size*scale))).render(text,False,color)
        x=max(3,min(surface.get_width()-label.get_width()-3,pos[0]))
        surface.blit(label,(round(x),round(pos[1])))

    def sprite(self,surface,index,dest):
        if not dest.colliderect(surface.get_rect()):return
        key=('prop',index,dest.size)
        if key not in self.scaled:self.scaled[key]=pygame.transform.scale(self.prop_frames[index],dest.size)
        surface.blit(self.scaled[key],dest)

    def draw(self,surface,level):
        scale=surface.get_width()/480;ox,oy=level.camera.offset
        view=pygame.Rect(ox,oy,480,270);room=level.rooms[level.room]
        if self.size!=surface.get_size():
            self.scaled.clear();self.size=surface.get_size()
        key=('bg',level.room)
        if key not in self.scaled:
            self.scaled[key]=pygame.transform.scale(self.backgrounds[level.room],(round(surface.get_width()*1.06),round(surface.get_height()*1.06)))
        image=self.scaled[key]
        progress=0 if level.game.reduce_effects else max(0,min(1,(ox-room.x)/160))
        surface.blit(image,(-round((image.get_width()-surface.get_width())*progress),-round((image.get_height()-surface.get_height())/2)))
        def project(rect):return pygame.Rect(*(round(v*scale) for v in rect.move(-ox,-oy)))
        for tile in level.tilemap.tiles_in('solid',view):
            if (tile.y-room.y)//16 in (18,19):continue
            self.sprite(surface,6,project(tile))
        for x in range(room.left,room.right,128):
            self.sprite(surface,3,project(pygame.Rect(x,room.y+288,128,32)))
        runs=[]
        for tile in level.tilemap.tiles_in('platforms',view):
            if runs and runs[-1].top==tile.top and runs[-1].right==tile.left:runs[-1].w+=tile.w
            else:runs.append(tile.copy())
        for rect in runs:
            rect.h=24
            self.sprite(surface,0,project(rect))
        for tile in level.tilemap.tiles_in('hazards',view):self.spikes.draw(surface,project(tile))
        for portal in level.portals:
            if portal.properties['room']!=level.room or not portal.rect.inflate(100,70).colliderect(view):continue
            locked=level.portal_locked(portal)
            visual=pygame.Rect(0,0,42,46);visual.midbottom=portal.rect.midbottom
            dest=project(visual);self.sprite(surface,4 if locked else 1,dest)
            name=ROOM_DATA[portal.properties['target']][1]
            if portal.properties['room']=='versiones' and portal.properties['target']=='inicio':name='Atajo: '+name
            self.text(surface,name,(dest.x-12*scale,dest.top-13*scale),scale,'#BAC8CB' if locked else '#FFE1A0')
            if portal.rect.inflate(20,16).colliderect(level.player.rect):
                self.text(surface,'Registro requerido' if locked else 'W / Arriba: abrir',(dest.x-20*scale,dest.top-25*scale),scale,'#A7D9D3',8)
        if level.room=='origen':
            visual=pygame.Rect(0,0,30,42);visual.midbottom=level.origin_document.rect.midbottom
            dest=project(visual);self.sprite(surface,5,dest)
            label='Origen recuperado' if level.word_done else 'Registro bloqueado' if level.indexador else 'W: recuperar origen'
            self.text(surface,label,(dest.x-28*scale,dest.top-13*scale),scale)
        if level.room=='inicio':
            dest=project(level.exits[0].rect)
            self.sprite(surface,1 if level.word_done else 4,dest)
            self.text(surface,'Escritorio' if level.word_done else 'Regresa con el origen',(dest.x,dest.y-13*scale),scale,size=8)
        for cp in level.checkpoints:
            if not cp.rect.inflate(30,30).colliderect(view):continue
            visual=pygame.Rect(0,0,16,26);visual.midbottom=cp.rect.midbottom
            self.sprite(surface,2,project(visual))
            if cp.active:
                dest=project(visual)
                pygame.draw.line(surface,'#8FE2DE',dest.bottomleft,dest.bottomright,max(1,round(scale)))
        layer=pygame.Surface((480,270),pygame.SRCALPHA)
        for entity in level.pickups:
            if entity.rect.colliderect(view):entity.draw(layer,(ox,oy))
        level.particles.draw(layer,(ox,oy))
        surface.blit(pygame.transform.scale(layer,surface.get_size()),(0,0))
        for enemy in level.enemies:
            if isinstance(enemy,Collector) and enemy.rect.inflate(150,70).colliderect(view):
                self.collector_art.draw(surface,enemy,(ox,oy),scale,level.game.reduce_effects)
        for rect,remaining,facing in level.collector_defeats:
            if rect.inflate(30,30).colliderect(view):self.collector_art.draw_defeat(surface,rect,remaining,facing,(ox,oy),scale,level.game.reduce_effects)
        boss=level.indexador
        if level.room=='origen' and boss and boss.alive:
            for rect,orphan in level.index_routes():
                dest=project(rect)
                self.sprite(surface,1 if orphan else 4,dest)
                self.text(surface,'SIN ÍNDICE' if orphan else 'INDEXADA',(dest.x-8*scale,dest.y-13*scale),scale,'#A8F1DD' if orphan else '#B8AD96',8)
            self.indexador_art.draw(surface,boss,(ox,oy),scale,level.game.reduce_effects)
        alpha=PraderaArt._player_alpha(level)
        if alpha:
            frame=character_frame(self.animations,level.player,level.game.reduce_effects,level.death_timer)
            if alpha<255:
                image,pivot,reference=frame;image=image.copy();image.set_alpha(alpha);frame=(image,pivot,reference)
            draw_character(surface,frame,((level.player.rect.centerx-ox)*scale,(level.player.rect.bottom-oy)*scale),18*scale,level.player.facing)
        if sword:=level.player.sword_rect():
            PraderaArt._draw_sword_arc(surface,project(sword),level.player.facing,scale)
        level._post_fx(surface)
        surface.fill('#101D2C',(0,0,surface.get_width(),round(57*scale)))
        self.text(surface,'Explorador / '+ROOM_DATA[level.room][1],(10*scale,6*scale),scale,size=12)
        route=' > '.join(ROOM_DATA[name][1] for name in level.path)
        self.text(surface,route,(10*scale,25*scale),scale,'#A8D4D1',8)
        objective='Vuelve a Este equipo por el atajo de Versiones' if level.word_done else self.OBJECTIVES[level.room]
        if not (level.room=='origen' and boss and boss.alive):
            self.text(surface,objective,(10*scale,42*scale),scale,size=8)
        self.text(surface,f'VIDA {level.player.hp}',(405*scale,8*scale),scale,size=9)
        if level.room=='origen' and boss and boss.alive:
            self.text(surface,f'INDEXADOR {boss.hp}/3 · '+('NÚCLEO EXPUESTO: espada' if boss.state=='exposed' else 'W: redirigir hacia SIN ÍNDICE'),(10*scale,42*scale),scale,'#FFE1A0',8)
        surface.fill('#101D2C',(0,surface.get_height()-round(20*scale),surface.get_width(),round(20*scale)))
        nearby=any(isinstance(e,Collector) and e.rect.inflate(180,50).colliderect(level.player.rect) for e in level.enemies)
        label=level.banner_text if level.banner.active else 'Recolector: rompe su visión o esquiva la garra. X / J: espada' if nearby else 'W: abrir carpeta | Espacio: saltar | X / J: espada | Esc: pausa'
        self.text(surface,label,(8*scale,surface.get_height()-16*scale),scale,size=8)
