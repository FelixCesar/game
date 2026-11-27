"""Explorador: viajar entre carpetas, recuperar la procedencia y abrir un retorno."""
import pygame
from general.core import save
from general.scenes.level_scene import LevelScene
from niveles._12_explorador.mapas.explorer_map import explorer_map,ROOM_DATA,ROOM_SIZE,LINKS
from niveles._12_explorador.enemigos.collector import Collector
from niveles._12_explorador.jefes.indexador import Indexador


class ExplorerScene(LevelScene):
    PATH_PREFIX='explorer_v2_path:'
    ORIGIN_FLAG='explorer_v2_origin'
    DISCOVERY_FLAG='explorer_v3_discovery'
    BOSS_FLAG='explorer_v3_indexador_done'

    def __init__(self,game,level_id='explorer'):
        super().__init__(game,level_id)

    @property
    def room(self):return self.path[-1]

    def _create_tilemap(self):return explorer_map()

    def _load(self):
        self.rooms={name:pygame.Rect(*data[0],*ROOM_SIZE) for name,data in ROOM_DATA.items()}
        self.path=['inicio']
        edges={(a,b) for a,b,*_ in LINKS}
        for flag in self.game.save['flags']:
            if not flag.startswith(self.PATH_PREFIX):continue
            candidate=flag[len(self.PATH_PREFIX):].split('/')
            if (candidate and candidate[0]=='inicio' and len(candidate)<=len(self.rooms)
                            and len(set(candidate))==len(candidate) and all(r in self.rooms for r in candidate)
                            and all(pair in edges for pair in zip(candidate,candidate[1:]))):
                self.path=candidate
        super()._load()
        self.portals=[o for o in self.tilemap.objects if o.type=='folder_portal']
        self.origin_document=next(o for o in self.tilemap.objects if o.type=='origin_document')
        self.word_done=self.BOSS_FLAG in self.game.save['flags']
        self.explorer_art=None
        self.collector_defeats=[]
        self.indexador=None
        if self.DISCOVERY_FLAG in self.game.save['flags'] and self.BOSS_FLAG not in self.game.save['flags']:
            self._start_indexador()
        self._position_room(restore=True)

    def _start_indexador(self):
        if self.indexador and self.indexador.alive:return
        room=self.rooms['origen']
        self.indexador=Indexador(room.x+317,room.y+240,{})
        self.indexador.activate()
        self.enemies.append(self.indexador)
        self.bosses.append(self.indexador)
        self._show_banner('W en la carpeta SIN ÍNDICE. Esquiva la carga y golpea el núcleo')

    def _movie(self,mode):
        from niveles._12_explorador.cinematicas.explorer_cinematic_scene import ExplorerCinematicScene
        self.game.scenes.push(ExplorerCinematicScene(self.game,self,mode))

    def index_routes(self):
        room=self.rooms['origen']
        orphan=(self.indexador.phase-1)%2 if self.indexador else 0
        return [(pygame.Rect(room.x+x-20,room.y+250,40,38),i==orphan)
                for i,x in enumerate((176,528))]

    def _position_room(self,restore=False):
        bounds=self.rooms[self.room]
        if not restore or not bounds.contains(self.player.rect):
            self.player.rect.midbottom=(bounds.x+112,bounds.y+288)
            self.player.pos.update(self.player.rect.topleft)
            self.checkpoint=tuple(self.player.pos)
        self.player.spawn.update(self.checkpoint or self.player.rect.topleft)
        self.player.vel.update(0,0)
        self.player.on_ground=False
        self.camera.bounds=bounds.copy()
        self.camera.update(self.player.rect,0,snap=True)

    def on_enter(self):
        self.game.save['level']='explorer'
        save.write(self.game.save)
        self._show_banner('W / Arriba: entrar en una carpeta. Busca el registro de origen')
        if 'explorer_v3_movie_entry' not in self.game.save['flags']:
            self._movie('entry')

    def portal_locked(self,portal):
        return portal.properties['room']=='versiones' and portal.properties['target']=='inicio' and not self.word_done

    def _puzzles(self):
        if self.player.dead or not self.game.input.pressed('interact'):return
        if self.room=='origen' and self.indexador and self.indexador.alive:
            for rect,orphan in self.index_routes():
                if rect.inflate(24,12).colliderect(self.player.rect):
                    if self.indexador.redirect(rect.centerx,orphan=orphan):
                        self.game.audio.play_sfx('ui_confirm.wav')
                        self._show_banner('Ruta fijada. ¡Apártate de la carga!' if orphan else 'Carpeta indexada: no atascará al guardián')
                    return
            self._show_banner('El Indexador bloquea las rutas. Busca la carpeta SIN ÍNDICE')
            return
        if self.room=='origen' and self.origin_document.rect.inflate(24,16).colliderect(self.player.rect):
            if not self.word_done:
                self._movie('discovery')
                return
            self._show_banner('Origen recuperado. Versiones tiene un atajo de regreso a Este equipo')
            return
        portal=next((p for p in self.portals if p.properties['room']==self.room and p.rect.inflate(20,16).colliderect(self.player.rect)),None)
        if portal is None:return
        if self.portal_locked(portal):
            self._show_banner('Atajo sin indexar: recupera el registro de origen')
            return
        target=portal.properties['target']
        self.path=self.path[:self.path.index(target)+1] if target in self.path else self.path+[target]
        self.checkpoint=None
        self._position_room()
        flags=self.game.save['flags']
        flags[:]=[f for f in flags if not f.startswith(self.PATH_PREFIX)]
        flags.append(self.PATH_PREFIX+'/'.join(self.path))
        save.write(self.game.save)
        self.game.audio.play_sfx('ui_confirm.wav')
        self._show_banner(ROOM_DATA[target][1])

    def update(self,dt):
        if self.game.scenes.top is not self:return
        super().update(dt)
        if self.game.scenes.top is self:
            self.collector_defeats=[(rect,remaining-dt,facing) for rect,remaining,facing in self.collector_defeats if remaining>dt]

    def _combat(self,dt):
        # El jefe de otra carpeta no simula ataques fuera de cámara.
        if self.indexador:self.indexador.active=self.room=='origen'
        super()._combat(dt)

    def _on_enemy_killed(self,enemy):
        if isinstance(enemy,Indexador):
            if enemy in self.bosses:self.bosses.remove(enemy)
            self._movie('defeat')
            return
        if isinstance(enemy,Collector):
            self.collector_defeats.append((enemy.rect.copy(),.55,enemy.facing))
            self.particles.emit(enemy.rect.center,1 if self.game.reduce_effects else 5,
                                ('#D8D1B2','#78915F','#AF8359'),speed=20,life=.35)
            self.game.audio.play_sfx('shatter.wav')
            return
        super()._on_enemy_killed(enemy)

    def _arena(self,*,introductions_only=False):
        self.camera.bounds=self.rooms[self.room].copy()
        return False

    def _go(self,target):
        if not self.word_done:return
        if 'explorer_v2_route_done' not in self.game.save['flags']:
            self.game.save['flags'].append('explorer_v2_route_done')
        if self.BOSS_FLAG in self.game.save['flags'] and 'explorer_done' not in self.game.save['flags']:
            self.game.save['flags'].append('explorer_done')
        save.write(self.game.save)
        super()._go(target)

    def draw_presentation(self,surface):
        if self.explorer_art is None:
            from niveles._12_explorador.arte.explorer_art import ExplorerArt
            self.explorer_art=ExplorerArt(self.game.assets,self.game.save['character'])
        self.explorer_art.draw(surface,self)
        self.last_frame=pygame.transform.scale(surface,(480,270))
        return True
