"""Tres fuentes recorribles; solo el contenido del vídeo responde a la pausa limitada."""
import pygame
from general.core import save
from general.core.camera import Camera
from general.scenes.level_scene import LevelScene
from general.world.level_loader import build_entities
from niveles._14_youtube.mapas.video_map import TABS,FLAGS,ANCHORS,GOALS,PAD_POINTS,video_map
from niveles._14_youtube.arte.video_playback import VideoPlayback
from general.world.tilemap import Tilemap
from niveles._14_youtube.enemigos.buffer import Buffer
from niveles._14_youtube.enemigos.intrusive_window import IntrusiveWindow


class YouTubeScene(LevelScene):
    TAB_PREFIX='video_v2_tab:'
    ANCHOR_PREFIX='video_v2_anchor:'
    ROUTE_FLAG='video_v2_route_done'

    def __init__(self,game,level_id='youtube'):
        super().__init__(game,level_id)

    def unlocked(self):
        flags=self.game.save['flags']
        return ['archivo']+(['anuncio'] if FLAGS['archivo'] in flags else [])+(
            ['directo'] if all(FLAGS[k] in flags for k in ('archivo','anuncio')) else [])

    def _anchor_name(self,tab):
        return 'end' if self.ANCHOR_PREFIX+tab+':end' in self.game.save['flags'] else 'start'

    def _load(self):
        self.tab='archivo'
        for flag in self.game.save['flags']:
            if flag.startswith(self.TAB_PREFIX) and flag[len(self.TAB_PREFIX):] in self.unlocked():
                self.tab=flag[len(self.TAB_PREFIX):]
        x,y=ANCHORS[self.tab][self._anchor_name(self.tab)]
        self.checkpoint=(x-5,y-14)
        super()._load()
        self.playback=VideoPlayback();self.video_times={name:0.0 for name in TABS}
        self.word_done=all(FLAGS[name] in self.game.save['flags'] for name in TABS)
        self.video_art=None
        self.ghost=None;self.in_video_arena=False;self.selected_signal=0
        self._spawn_video_obstacles()
        if ('video_v3_arena' in self.game.save['flags'] and
            'video_v3_boss_defeated' not in self.game.save['flags']):self._start_video_boss()

    def _spawn_video_obstacles(self):
        self.video_defeats=[]
        if self.tab=='archivo':
            self.enemies.append(Buffer(480,170,{'patrol_min':440,'patrol_max':500}))
        elif self.tab=='anuncio':self.enemies.append(IntrusiveWindow(416,480))
        else:
            self.enemies.extend((Buffer(640,234,{'patrol_min':552,'patrol_max':656}),
                                 IntrusiveWindow(672,224)))

    def _create_tilemap(self):return video_map(self.tab)

    def on_enter(self):
        self.game.save['level']='youtube';save.write(self.game.save)
        self._show_banner('T / View: pausar el vídeo. W: capturar o cambiar en los anclajes')
        if ('video_v3_boss_defeated' in self.game.save['flags'] and
            'youtube_done' not in self.game.save['flags']):self._movie('defeat')
        elif 'video_v3_movie_entry' not in self.game.save['flags']:self._movie('entry')

    def _movie(self,mode):
        from niveles._14_youtube.cinematicas.video_cinematic_scene import VideoCinematicScene
        self.game.scenes.push(VideoCinematicScene(self.game,self,mode))

    def _start_video_boss(self):
        from niveles._14_youtube.jefes.video_ghost import VideoGhost
        self.tab='directo';self.tilemap=video_map('directo')
        self.checkpoints=[]
        entities=build_entities(self.tilemap,self.level_id,set(self.game.save['fragments']),self.game.assets)
        self.exits=entities.exits
        self.in_video_arena=True;self.playback.resume()
        self.enemies=[];self.tilemap.moving=[]
        # Una pasarela continua reemplaza los huecos durante el duelo de interfaz.
        for col in range(22,50):self.tilemap.layers['platforms'][10][col]=True
        self.player.rect.midbottom=(496,160);self.player.pos.update(self.player.rect.topleft)
        self.player.vel.update(0,0);self.player.on_ground=True
        self.ghost=VideoGhost();self.ghost.activate();self.enemies.append(self.ghost)
        flags=self.game.save['flags']
        flags[:]=[f for f in flags if not f.startswith(self.TAB_PREFIX)]
        flags.append(self.TAB_PREFIX+'directo')
        if 'video_v3_arena' not in flags:flags.append('video_v3_arena')
        self._set_anchor('end');save.write(self.game.save)
        self.camera.bounds=pygame.Rect(336,0,480,270)
        self.camera.update(self.player.rect,0,snap=True)
        self._show_banner('Q / E: buscar señal · W: silenciar · X / J: golpear')
        self._play_level_music()

    def on_safe_pad(self):
        return self.player.on_ground and self._static_support() and any(
            self.player.rect.bottom==y and abs(self.player.rect.centerx-x)<=56
            for x,y in PAD_POINTS[self.tab])

    def _static_support(self):
        feet=pygame.Rect(self.player.rect.left,self.player.rect.bottom,self.player.rect.w,1)
        return bool(self.tilemap.solids_in(feet) or Tilemap.tiles_in(self.tilemap,'platforms',feet))

    def _set_anchor(self,name):
        flags=self.game.save['flags'];prefix=self.ANCHOR_PREFIX+self.tab+':'
        flags[:]=[f for f in flags if not f.startswith(prefix)]
        flags.append(prefix+name)
        x,y=ANCHORS[self.tab][name]
        self.checkpoint=(x-5,y-14);self.player.spawn.update(self.checkpoint)

    def _activate(self,cp):
        super()._activate(cp)
        self._set_anchor(min(ANCHORS[self.tab],key=lambda key:abs(ANCHORS[self.tab][key][0]-cp.rect.centerx)))
        save.write(self.game.save)

    def _checkpoint_heals(self,checkpoint):
        return not checkpoint.active

    def _switch_tab(self,target):
        if self.in_video_arena:return False
        if target not in self.unlocked():return False
        if not self.player.on_ground or not any(self.player.rect.bottom==y and
            abs(self.player.rect.centerx-x)<=28 for x,y in ANCHORS[self.tab].values()):return False
        self.video_times[self.tab]=self.playback.time
        self.tab=target;self.playback.resume();self.playback.time=self.video_times[target]
        self.tilemap=video_map(target)
        for platform in self.tilemap.moving:platform.update(self.playback.time)
        entities=build_entities(self.tilemap,self.level_id,set(self.game.save['fragments']),self.game.assets)
        self.enemies=entities.enemies;self.pickups=entities.pickups
        self.checkpoints=entities.checkpoints;self.exits=entities.exits
        self.triggers=entities.triggers;self.talkers=entities.talkers
        self._spawn_video_obstacles()
        x,y=ANCHORS[target][self._anchor_name(target)]
        self.player.rect.midbottom=(x,y);self.player.pos.update(self.player.rect.topleft)
        self.player.vel.update(0,0);self.player.on_ground=False
        self._set_anchor(self._anchor_name(target))
        for cp in self.checkpoints:cp.active=cp.rect.midbottom==(x,y)
        self.camera=Camera(self.tilemap.width,self.tilemap.height)
        self.camera.update(self.player.rect,0,snap=True)
        flags=self.game.save['flags'];flags[:]=[f for f in flags if not f.startswith(self.TAB_PREFIX)]
        flags.append(self.TAB_PREFIX+target);save.write(self.game.save)
        self._show_banner('Fuente activa: '+target.upper());self.game.audio.play_sfx('ui_confirm.wav')
        return True

    def _puzzles(self):
        if self.in_video_arena:
            if self.player.dead:return
            if self.game.input.pressed('prev_glitch'):self.selected_signal=(self.selected_signal-1)%3
            if self.game.input.pressed('next_glitch'):self.selected_signal=(self.selected_signal+1)%3
            if self.game.input.pressed('interact'):
                ok=self.ghost.mute(self.selected_signal)
                self.game.audio.play_sfx('intro_click.wav' if ok else 'ui_back.wav')
                if ok:self._show_banner('Señal silenciada. ¡Acércate y golpea una vez!')
            return
        if self.player.dead or not self.player.on_ground or not self.game.input.pressed('interact'):return
        if GOALS[self.tab].inflate(24,16).colliderect(self.player.rect):
            if not self.playback.paused:
                self._show_banner('Fija este fotograma con T / View antes de capturarlo');return
            flag=FLAGS[self.tab]
            if flag not in self.game.save['flags']:self.game.save['flags'].append(flag)
            self._set_anchor('end')
            self.word_done=all(FLAGS[name] in self.game.save['flags'] for name in TABS)
            save.write(self.game.save);self.game.audio.play_sfx('checkpoint.wav')
            self._show_banner('Habitación localizada. Salida por el anclaje derecho' if self.word_done else
                              'Fotograma conservado. W en el anclaje: siguiente pestaña')
            return
        for x,y in ANCHORS[self.tab].values():
            rect=pygame.Rect(x-14,y-30,28,30)
            if rect.inflate(16,8).colliderect(self.player.rect):
                available=self.unlocked()
                if len(available)==1:
                    self._show_banner('Recupera primero el fotograma del Archivo');return
                self._switch_tab(available[(available.index(self.tab)+1)%len(available)])
                return

    def update(self,dt):
        if self.game.scenes.top is not self:return
        if self.game.input.pressed('pause') or self.player.dead:
            super().update(dt);return
        if self.game.input.pressed('video_pause'):
            ok=self.playback.toggle()
            self.game.audio.play_sfx('intro_click.wav' if ok else 'ui_back.wav')
            if not ok:self._show_banner('Espera un instante antes de volver a pausar' if self.playback.cooldown>0 else
                                        'Reserva insuficiente. Recupérala sobre un apoyo marcado')
        rider=next((p for p in self.tilemap.moving if self.player.on_ground and not self._static_support() and
                    self.player.rect.bottom==p.rect.top and
                    self.player.rect.right>p.rect.left and self.player.rect.left<p.rect.right),None)
        old=rider.rect.copy() if rider else None
        before=self.playback.time
        self.playback.update(dt,safe=self.on_safe_pad())
        self.tilemap.video_dt=self.playback.time-before
        self.tilemap.video_paused=self.playback.paused
        for platform in self.tilemap.moving:platform.update(self.playback.time)
        if rider:
            self.player.pos+=pygame.Vector2(rider.rect.x-old.x,rider.rect.y-old.y)
            self.player.rect.topleft=(round(self.player.pos.x),round(self.player.pos.y))
        super().update(dt)
        if self.game.scenes.top is self:
            if self.in_video_arena:
                self.player.rect.x=max(352,min(800-self.player.rect.w,self.player.rect.x))
                self.player.pos.x=self.player.rect.x
            self.video_defeats=[(kind,rect,time-dt,facing) for kind,rect,time,facing in self.video_defeats if time>dt]

    def _combat(self,dt):
        if self.player.dead:return
        previous={id(enemy):enemy.state for enemy in self.enemies if isinstance(enemy,(Buffer,IntrusiveWindow)) or enemy is self.ghost}
        for enemy in self.enemies:
            if isinstance(enemy,IntrusiveWindow):enemy.sheltered=self.on_safe_pad()
        super()._combat(dt)
        for enemy in self.enemies:
            if id(enemy) in previous and previous[id(enemy)]!=enemy.state:
                if enemy.state=='warn':self.game.audio.play_sfx('ui_back.wav')
                elif enemy.state=='attack':self.game.audio.play_sfx('intro_scrape.wav')

    def _on_enemy_killed(self,enemy):
        if enemy is self.ghost:
            if 'video_v3_boss_defeated' not in self.game.save['flags']:
                self.game.save['flags'].append('video_v3_boss_defeated')
            save.write(self.game.save);self._movie('defeat');return
        if isinstance(enemy,(Buffer,IntrusiveWindow)):
            self.video_defeats.append((0 if isinstance(enemy,Buffer) else 1,enemy.rect.copy(),.6,enemy.facing))
            self.particles.emit(enemy.rect.center,1 if self.game.reduce_effects else 5,
                                ('#DDB976','#A5DFE5','#7487A2'),speed=26,life=.3)
            self.game.audio.play_sfx('shatter.wav')
            return
        super()._on_enemy_killed(enemy)

    def _go(self,target):
        if not self.word_done:return
        if self.ROUTE_FLAG not in self.game.save['flags']:self.game.save['flags'].append(self.ROUTE_FLAG)
        if 'youtube_done' not in self.game.save['flags']:
            if self.in_video_arena:return
            if 'video_v3_boss_defeated' in self.game.save['flags']:self._movie('defeat')
            elif 'video_v3_movie_boss' not in self.game.save['flags']:self._movie('boss')
            else:self._start_video_boss()
            return
        save.write(self.game.save)
        super()._go(target)

    def _arena(self,*,introductions_only=False):
        if self.in_video_arena:self.camera.bounds=pygame.Rect(336,0,480,270)
        else:self.camera.bounds=pygame.Rect(0,0,self.tilemap.width,self.tilemap.height)
        return False

    def draw_presentation(self,surface):
        if self.video_art is None:
            from niveles._14_youtube.arte.video_art import VideoArt
            self.video_art=VideoArt(self.game.assets,self.game.save['character'])
        self.video_art.draw(surface,self)
        self.last_frame=pygame.transform.scale(surface,(480,270))
        return True
