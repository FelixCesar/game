"""Primer recorrido musical: secuencias al compás y ecualizadores con aviso."""
from niveles._11_spotify import config as cfg
import math
import pygame
from general.core import save
from general.scenes.level_scene import LevelScene
from niveles._08_word.arte.word_platforms import MovingPage,WordTilemap,move_pages
from niveles._11_spotify.jefes.dj_shuffle import DJShuffle


class SpotifyScene(LevelScene):
    BEAT = cfg.SPOTIFY_ESCENA_PULSO
    WINDOW = cfg.SPOTIFY_ESCENA_VENTANA
    SOUNDS=('spotify_downbeat.wav','spotify_tick.wav','ui_confirm.wav','ui_back.wav','offline_charge.wav')

    def __init__(self,game,level_id='spotify'):super().__init__(game,level_id)

    def _load(self):
        self.pause_music();self.score=None
        super()._load();self.spotify_art=None;self.consoles=[];self.last_audio_beat=-1
        self.dj_release=None
        if 'spotify_done' in self.game.save['flags']:
            self.enemies=[e for e in self.enemies if not isinstance(e,DJShuffle)];self.bosses=[]
        self.pages=[MovingPage(o) for o in self.tilemap.objects if o.type=='moving_page']
        self.tilemap=WordTilemap(self.tilemap,self.pages)
        self.streak=0;self.last_hit=None;self.active_console=None
        self.equalizers=[o.rect for o in self.tilemap.objects if o.type=='equalizer']
        for obj in self.tilemap.objects:
            if obj.type!='beat_console':continue
            key=int(obj.properties['console_id']);gate=int(obj.properties['gate_col'])
            restored=f'spotify_track_{key}' in self.game.save['flags']
            self.consoles.append((key,obj.rect,gate,restored))
            if restored:self._clear_gate(gate)
        self.word_done=all(c[3] for c in self.consoles)
        if sorted(c[0] for c in self.consoles)!=[0,1,2]:raise ValueError('Spotify requiere tres consolas únicas')

    def _clear_gate(self,gate):
        for row in range(14):self.tilemap.layers['solid'][row][gate]=None

    def near_console(self):
        return next((c for c in self.consoles if not c[3] and c[1].inflate(32,8).colliderect(self.player.rect)),None)

    @property
    def exit_open(self):return self.word_done and not self.bosses

    def _arena(self,*,introductions_only=False):
        lock=next((r for r in self.camera_locks if r.contains(self.player.rect)),None)
        self.camera.bounds=lock or pygame.Rect(0,0,self.tilemap.width,self.tilemap.height)
        boss=next(iter(self.bosses),None)
        if self.word_done and lock and boss and not boss.active and not self.player.dead and self.player.rect.centerx>=boss.pad.centerx-96:
            from niveles._11_spotify.cinematicas.spotify_boss_intro_scene import SpotifyBossIntroScene
            if SpotifyBossIntroScene.ENTRY_FLAG not in self.game.save['flags']:
                if introductions_only:
                    self.camera.update(self.player.rect,0,snap=True)
                    self.game.scenes.push(SpotifyBossIntroScene(self.game,self,boss));return True
            elif not introductions_only:boss.activate()
        return False

    @property
    def beat_number(self):return math.floor(self.time/self.BEAT)

    @property
    def on_beat(self):return abs(self.time/self.BEAT-round(self.time/self.BEAT))*self.BEAT<=self.WINDOW

    @property
    def equalizer_phase(self):
        return ('safe','warn','active','active')[self.beat_number%4]

    def _hazards(self):
        super()._hazards()
        if self.equalizer_phase=='active':
            for rect in self.equalizers:
                if rect.colliderect(self.player.rect):self._hurt(cfg.SPOTIFY_ESCENA_PELIGRO_DANO,rect.centerx);break
        for boss in self.bosses:
            if boss.active and boss.state=='attack':
                for rect in boss.zones():
                    if rect.colliderect(self.player.rect):self._hurt(cfg.DJ_ALEATORIO_DANO,rect.centerx);break

    def _puzzles(self):
        boss=next((b for b in self.bosses if b.active),None)
        if boss:
            if self.game.input.pressed('interact'):
                if boss.try_pause(self.player):
                    self.game.audio.play_sfx('ui_confirm.wav');self._show_banner(f'Mezcla silenciada {boss.max_hp-boss.hp}/{boss.max_hp}')
                    if not boss.alive:self._on_enemy_killed(boss)
                else:self._show_banner('Esquiva primero. W en la mesa cuando aparezca PAUSA')
            return
        console=self.near_console()
        if console is None or not self.player.on_ground or self.player.stun.active:
            self.streak=0;self.last_hit=None;self.active_console=None;return
        key,rect,gate,_=console
        if self.active_console!=key:self.streak=0;self.last_hit=None;self.active_console=key
        beat=round(self.time/self.BEAT)
        if self.last_hit is not None and self.time>(self.last_hit+1)*self.BEAT+self.WINDOW:
            self.streak=0;self.last_hit=None
        if not self.game.input.pressed('interact'):return
        if not self.on_beat:
            self.streak=0;self.last_hit=None
            self._show_banner('Fuera de pulso. Pulsa cuando el aro esté verde')
            self.game.audio.play_sfx('ui_back.wav');return
        if beat==self.last_hit:return
        self.streak=self.streak+1 if self.last_hit is not None and beat==self.last_hit+1 else 1
        self.last_hit=beat;self.game.audio.play_sfx('ui_confirm.wav')
        if self.streak<key+3:return
        self.consoles=[(k,r,g,True if k==key else done) for k,r,g,done in self.consoles]
        self._clear_gate(gate);self.word_done=all(c[3] for c in self.consoles)
        flag=f'spotify_track_{key}'
        if flag not in self.game.save['flags']:self.game.save['flags'].append(flag)
        self.streak=0;self.last_hit=None
        self._show_banner(f'Pista {key+1} sincronizada')
        if not save.write(self.game.save):self._show_banner('Pista sincronizada; no se pudo guardar')

    def update(self,dt):
        before={b:b.state for b in self.bosses}
        for boss in self.bosses:boss.clock=self.time
        if not self.game.input.pressed('pause') and self._arena(introductions_only=True):return
        if not (self.game.input.pressed('pause') and not self.player.dead):move_pages(self.pages,self.player,dt * cfg.MULTIPLICADOR_VELOCIDAD_PLATAFORMAS)
        super().update(dt)
        if self.game.scenes.top is not self:
            self.pause_music()
            # Una escena puede abrirse después de la física y antes de avanzar el reloj.
            for page in self.pages:page.time=self.time%page.period;page.update(0)
            return
        for boss in self.bosses:
            if boss.state=='attack' and before.get(boss)!='attack':self.game.audio.play_sfx('offline_charge.wav')
        if self.dj_release:
            boss,remaining=self.dj_release
            self.dj_release=(boss,remaining-dt) if remaining>dt else None
        if self.game.audio.enabled:
            if self.score is None:
                from general.core.spotify_music import SpotifyMusic
                self.score=SpotifyMusic(self.game.audio,self.BEAT)
            dj=next((b for b in self.bosses if b.active),None)
            if dj and dj.state=='stagger':self.score.stop()
            else:self.score.update(self.time,boss=dj is not None)
        elif self.score:self.score.stop()
        beat=self.beat_number
        if beat!=self.last_audio_beat:
            self.last_audio_beat=beat
            self.game.audio.play_sfx('spotify_downbeat.wav' if beat%4==0 else 'spotify_tick.wav')

    def pause_music(self):
        if getattr(self,'score',None):self.score.stop()

    def on_exit(self):self.pause_music()

    def _go(self,target):
        if target=='desktop':
            if not self.word_done:self._show_banner('Sincroniza las tres pistas antes de salir');return
            if self.bosses:self._show_banner('Silencia a DJ Shuffle antes de salir');return
            if 'spotify_route_done' not in self.game.save['flags']:self.game.save['flags'].append('spotify_route_done')
            from niveles._11_spotify.cinematicas.spotify_ending_scene import SpotifyEndingScene
            if self.game.scenes.top is not self:return
            if SpotifyEndingScene.EXIT_FLAG not in self.game.save['flags']:
                self.game.scenes.push(SpotifyEndingScene(self.game,self,exiting=True));return
        super()._go(target)

    def _on_enemy_killed(self,enemy):
        if not isinstance(enemy,DJShuffle):return super()._on_enemy_killed(enemy)
        if enemy not in self.bosses:return
        self.bosses.remove(enemy);self.enemies=[e for e in self.enemies if e is not enemy]
        enemy.spawned.clear();self.dj_release=(enemy,.8)
        for flag in ('spotify_route_done','spotify_done'):
            if flag not in self.game.save['flags']:self.game.save['flags'].append(flag)
        self.game.save['level']='desktop'
        if not save.write(self.game.save):self._show_banner('DJ silenciado; no se pudo guardar')
        else:self._show_banner('DJ silenciado. La salida está abierta')
        self.particles.emit(enemy.rect.center,2 if self.game.reduce_effects else 12,('#87E7C7','#E6BA6A'),speed=30,life=.5)
        from niveles._11_spotify.cinematicas.spotify_ending_scene import SpotifyEndingScene
        if not enemy.alive and not self.player.dead and self.game.scenes.top is self and SpotifyEndingScene.SAVE_FLAG not in self.game.save['flags']:
            self.dj_release=None;self.game.scenes.push(SpotifyEndingScene(self.game,self))

    def draw_presentation(self,surface):
        if self.spotify_art is None:
            from niveles._11_spotify.arte.spotify_art import SpotifyArt
            try:self.spotify_art=SpotifyArt(self.game.assets,self.game.save['character'])
            except (OSError,ValueError,pygame.error):self.spotify_art=False
        if self.spotify_art is False:return False
        self.spotify_art.draw(surface,self);self.last_frame=pygame.transform.scale(surface,(480,270));return True

    def draw(self,surface):
        super().draw(surface)
        from niveles._11_spotify.arte.spotify_art import draw_devices,draw_dj_cues
        draw_devices(surface,self,1)
        draw_dj_cues(surface,self,1)
        for page in self.pages:
            rect=page.rect.move(-self.camera.offset[0],-self.camera.offset[1])
            surface.fill('#35594F',rect);pygame.draw.line(surface,'#87E7C7',rect.topleft,rect.topright,1)
        font=self.game.assets.font(None,12)
        boss=next((b for b in self.bosses if b.active),None)
        message=('W en la mesa: '+('PAUSA AHORA' if boss.pause_open else 'espera el cuarto pulso')) if boss else 'W/Arriba al compas: '+('AHORA' if self.on_beat else 'espera')
        label=font.render(message,False,'#87E7C7')
        surface.fill('#101F30',(0,250,480,20));surface.blit(label,(8,255))
