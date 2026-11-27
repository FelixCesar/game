"""Papelera: restauraciones, purgas temporizadas y Archivo Corrupto."""
from niveles._10_papelera import config as cfg
import pygame
from general.core import save
from general.entities.entity import Entity
from niveles._10_papelera.jefes.corrupt_file import CorruptFile,FileShard
from general.scenes.level_scene import LevelScene


class RecycleScene(LevelScene):
    RESTORE_TIME = cfg.PAPELERA_ESCENA_RESTAURAR_TIEMPO
    BOSS_SOUNDS = cfg.PAPELERA_ESCENA_JEFE_SONIDOS
    MEMORIES = cfg.PAPELERA_ESCENA_RECUERDOS

    def __init__(self,game,level_id='recycle'):
        super().__init__(game,level_id)

    def _load(self):
        super()._load();self.recycle_art=None;self.archives=[]
        self.purge_lanes=[(obj.rect,float(obj.properties.get('offset',0))) for obj in self.tilemap.objects if obj.type=='purge_lane']
        self.restore_target=None;self.restore_progress=0.0;self.file_release=None
        for obj in self.tilemap.objects:
            if obj.type!='restore_archive':continue
            archive=Entity(*obj.rect);archive.key=int(obj.properties['archive_id'])
            archive.name=str(obj.properties['file_name']);archive.gate_col=int(obj.properties['gate_col'])
            if not 0<=archive.gate_col<self.tilemap.cols:raise ValueError('Barrera de archivo fuera del mapa')
            archive.restored=f'recycle_restored_{archive.key}' in self.game.save['flags']
            self.archives.append(archive)
        self.archives.sort(key=lambda a:a.key)
        if [a.key for a in self.archives]!=[0,1,2]:raise ValueError('Papelera requiere tres archivos únicos')
        for archive in self.archives:
            if archive.restored:self._clear_gate(archive)
        self.word_done=all(a.restored for a in self.archives)

    @property
    def exit_open(self):return self.word_done and not self.bosses

    def purge_phase(self,offset):
        phase=(self.time+offset)%3.6
        return 'safe' if phase<2 else 'warn' if phase<2.9 else 'active'

    def _hazards(self):
        super()._hazards()
        for rect,offset in self.purge_lanes:
            if self.purge_phase(offset)=='active' and rect.colliderect(self.player.rect):
                self._hurt(cfg.PAPELERA_ESCENA_PELIGRO_DANO,rect.centerx);break

    def _arena(self,*,introductions_only=False):
        if not self.word_done:
            self.camera.bounds=pygame.Rect(0,0,self.tilemap.width,self.tilemap.height)
            return False
        lock=next((r for r in self.camera_locks if r.contains(self.player.rect)),None)
        boss=next(iter(self.bosses),None)
        if lock and boss and not boss.active and not self.player.dead:
            self.camera.bounds=lock
            if introductions_only:return False
            recovered_clip='clip' not in self.game.save['glitches']
            if recovered_clip:
                self.player.unlock('clip');self.game.save['glitches'].append('clip')
            from niveles._10_papelera.cinematicas.recycle_boss_intro_scene import RecycleBossIntroScene
            if RecycleBossIntroScene.ENTRY_FLAG not in self.game.save['flags']:
                self.camera.update(self.player.rect,0,snap=True)
                self.game.scenes.push(RecycleBossIntroScene(self.game,self,boss))
                return True
            boss.activate();self.game.audio.play_music('recycle_boss.wav')
            return False
        return super()._arena(introductions_only=introductions_only)

    def _puzzles(self):
        boss=next(iter(self.bosses),None)
        if boss and self.game.input.held('interact') and boss.restore_core(self.player):
            self.game.audio.play_sfx('ui_confirm.wav')
            self._show_banner(f'Núcleo restaurado {boss.max_hp-boss.hp}/{boss.max_hp}. Retírate de la carcasa')
            if not boss.alive:self._on_enemy_killed(boss)

    def _on_enemy_killed(self,enemy):
        if not isinstance(enemy,CorruptFile):return super()._on_enemy_killed(enemy)
        if enemy in self.bosses:self.bosses.remove(enemy)
        self.enemies=[e for e in self.enemies if e is not enemy and not isinstance(e,FileShard)]
        enemy.spawned.clear();self.file_release=(enemy,.8)
        if 'recycle_done' not in self.game.save['flags']:self.game.save['flags'].append('recycle_done')
        self.game.save['level']='desktop';save.write(self.game.save)
        self.particles.emit(enemy.core_rect.center,2 if self.game.reduce_effects else 14,
                            ('#87E7C7','#FFE2A7','#80A9D8'),speed=35,life=.5)
        self._play_level_music();self.game.audio.play_sfx('checkpoint.wav')
        self._show_banner('Archivo restaurado. La salida está abierta')
        from niveles._10_papelera.cinematicas.recycle_ending_scene import RecycleEndingScene
        if not enemy.alive and not self.player.dead and self.game.scenes.top is self and RecycleEndingScene.SAVE_FLAG not in self.game.save['flags']:
            self.file_release=None
            self.game.scenes.push(RecycleEndingScene(self.game,self))

    def _clear_gate(self,archive):
        for row in range(14):self.tilemap.layers['solid'][row][archive.gate_col]=None

    def near_archive(self):
        return next((a for a in self.archives if not a.restored and a.rect.inflate(32,8).colliderect(self.player.rect)),None)

    def update(self,dt):
        before={b:b.state for b in self.bosses}
        super().update(dt)
        if self.game.scenes.top is not self:return
        for boss in self.bosses:
            if boss.active and boss.state!=before.get(boss):
                sound=self.BOSS_SOUNDS.get(boss.state)
                if sound:self.game.audio.play_sfx(sound)
        if self.file_release:
            boss,remaining=self.file_release
            self.file_release=(boss,remaining-dt) if remaining>dt else None
        archive=self.near_archive()
        if self.player.dead or not self.player.on_ground or self.player.stun.active or not self.game.input.held('interact') or archive is None:
            self.restore_target=None;self.restore_progress=0.0;return
        if self.restore_target is not archive:self.restore_progress=0.0
        self.restore_target=archive;self.restore_progress+=max(0,dt)
        if self.restore_progress+1e-8<self.RESTORE_TIME:return
        archive.restored=True;self._clear_gate(archive)
        flag=f'recycle_restored_{archive.key}'
        if flag not in self.game.save['flags']:self.game.save['flags'].append(flag)
        self.word_done=all(a.restored for a in self.archives)
        self.restore_target=None;self.restore_progress=0.0
        self.game.audio.play_sfx('checkpoint.wav')
        self.particles.emit(archive.rect.center,2 if self.game.reduce_effects else 8,
                            ('#87E7C7','#FFE2A7','#80A9D8'),speed=25,life=.4)
        self._show_banner(f'{archive.name}: {self.MEMORIES[archive.key]}')
        if not save.write(self.game.save):self._show_banner('Archivo restaurado; no se pudo guardar el progreso')

    def _go(self,target):
        if target=='desktop':
            if not self.exit_open:
                self._show_banner('Restaura el núcleo antes de salir' if self.word_done else 'Recupera los tres archivos antes de salir');return
            if 'recycle_route_done' not in self.game.save['flags']:self.game.save['flags'].append('recycle_route_done')
            from niveles._10_papelera.cinematicas.recycle_ending_scene import RecycleEndingScene
            if RecycleEndingScene.EXIT_FLAG not in self.game.save['flags']:
                if self.game.scenes.top is self:self.game.scenes.push(RecycleEndingScene(self.game,self,exiting=True))
                return
        super()._go(target)

    def draw_presentation(self,surface):
        if self.recycle_art is None:
            from niveles._10_papelera.arte.recycle_art import RecycleArt
            try:self.recycle_art=RecycleArt(self.game.assets,self.game.save['character'])
            except (OSError,ValueError,pygame.error):self.recycle_art=False
        if self.recycle_art is False:return False
        self.recycle_art.draw(surface,self);self.last_frame=pygame.transform.scale(surface,(480,270))
        return True

    def draw(self,surface):
        super().draw(surface);font=self.game.assets.font(None,12)
        for archive in self.archives:
            rect=archive.rect.move(-self.camera.offset[0],-self.camera.offset[1])
            surface.fill('#4BBF9C' if archive.restored else '#456286',rect)
            label=font.render('OK' if archive.restored else 'W: restaurar',False,'#FFF1CC')
            surface.blit(label,label.get_rect(midbottom=(rect.centerx,rect.top-3)))
