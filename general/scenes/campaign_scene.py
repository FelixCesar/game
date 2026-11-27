"""Campaña ampliada: retos de exploración y cierre narrativo de Cursor."""
import pygame

import settings as s
from general.core import save
from niveles._15_umbral.jefes.cursor_boss import CursorBoss
from niveles._13_whatsapp.jefes.family_group import FamilyGroup
from niveles._14_youtube.jefes.ghost_tab import GhostTab
from niveles._03_mazmorra.enemigos.seal_warden import SealWarden
from niveles._04_bastidores.enemigos.eraser_drone import EraserDrone
from general.scenes.level_scene import LevelScene
from general.scenes.dialog_scene import DialogScene
from general.world.campaign_maps import campaign_map, OBJECTIVES, TITLES


class CampaignScene(LevelScene):
    ACT1_DEFEAT_TIME = s.CAMPANA_ACTO1_DERROTA_TIEMPO
    NODO_ALCANCE = s.CAMPANA_NODO_ALCANCE
    ECO_TIEMPO = s.CAMPANA_ECO_TIEMPO
    READ_TIME = s.CAMPANA_LECTURA_TIEMPO
    AD_TIME = s.CAMPANA_ANUNCIO_TIEMPO
    PULSE_PERIOD = s.CAMPANA_PULSO_PERIODO
    UPDATE_LIMIT = s.CAMPANA_ACTUALIZACION_LIMITE
    VERIFY_TIME = s.CAMPANA_VERIFICACION_TIEMPO
    FAMILY_CONSOLE = pygame.Rect(2608, 272, 24, 16)
    TAB_CONSOLE = pygame.Rect(2608, 272, 24, 16)
    INTRO = s.CAMPANA_INTRODUCCION

    def _create_tilemap(self):
        return campaign_map(self.level_id)

    def _load(self):
        super()._load()
        self.campaign_art = None
        self.act1_defeats = []
        self.nodes = sorted((o for o in self.tilemap.objects if o.type == 'campaign_node'),
                            key=lambda o: o.properties['index'])
        self.stage = 0
        while f'{self.level_id}_node_{self.stage}' in self.game.save['flags'] and self.stage < len(self.nodes):
            self._clear_gate(self.stage)
            self.stage += 1
        self.word_done = self.stage == len(self.nodes) and self.level_id != 'root'
        self.echo = None
        self.read_progress = 0.0
        self.active_tab = 0
        self.ad_started = None
        self.update_clock = 0.0
        self.final_started = False
        self.frame_dt = 0.0
        self.tab_platforms = [(row, col, tile) for row, line in enumerate(self.tilemap.layers['platforms'])
                              for col, tile in enumerate(line) if tile]
        self.bosses = []
        self.family_read = 0.0
        if self.level_id == 'youtube' and not any(flag in self.game.save['flags'] for flag in ('youtube_boss_done', 'youtube_done')):
            boss = GhostTab(2670, 252)
            self.bosses.append(boss)
            self.enemies.append(boss)
            self.word_done = False
            if 'youtube_boss_intro' not in self.game.save['flags']:
                from niveles._14_youtube.cinematicas.ghost_intro_scene import GhostIntroScene
                for path in GhostIntroScene.SOURCES:self.game.assets.image(path)
                for name in GhostIntroScene.SOUNDS:self.game.assets.sound(f'sounds/{name}')
        if self.level_id == 'whatsapp' and not any(flag in self.game.save['flags'] for flag in ('whatsapp_boss_done', 'whatsapp_done')):
            boss = FamilyGroup(2670, 252)
            self.bosses.append(boss)
            self.enemies.append(boss)
            self.word_done = False
            if 'whatsapp_boss_intro' not in self.game.save['flags']:
                from niveles._13_whatsapp.cinematicas.family_intro_scene import FamilyIntroScene
                for path in FamilyIntroScene.SOURCES:self.game.assets.image(path)
                for name in FamilyIntroScene.SOUNDS:self.game.assets.sound(f'sounds/{name}')
        if self.level_id == 'root':
            boss = CursorBoss(2670, 256)
            self.bosses.append(boss)
            self.enemies.append(boss)
            if 'root_done' in self.game.save['flags']:
                self.enemies.remove(boss)
                self.bosses.clear()
                self.word_done = True
        self._show_banner(TITLES[self.level_id])

    def on_enter(self):
        self.game.save['level'] = self.level_id
        save.write(self.game.save)
        flag = f'{self.level_id}_intro'
        if flag not in self.game.save['flags']:
            self.game.save['flags'].append(flag)
            save.write(self.game.save)
            self.game.scenes.push(DialogScene(self.game, self.INTRO[self.level_id]))

    def _clear_gate(self, index):
        col = (index+1)*40
        for row in range(18):
            self.tilemap.layers['solid'][row][col] = None

    def _complete_node(self):
        if self.stage >= len(self.nodes):
            return
        self._clear_gate(self.stage)
        flag = f'{self.level_id}_node_{self.stage}'
        if flag not in self.game.save['flags']:
            self.game.save['flags'].append(flag)
        self.stage += 1
        self.echo = None
        self.read_progress = 0.0
        self.ad_started = None
        self.word_done = self.stage == len(self.nodes) and not self.bosses
        self.game.audio.play_sfx('checkpoint.wav')
        if not save.write(self.game.save):
            self._show_banner('Prueba superada; no se pudo guardar')
        else:
            self._show_banner('Ruta abierta' if self.word_done else 'Sello abierto. Continúa')

    def _puzzles(self):
        if self.level_id == 'youtube' and self.stage == len(self.nodes) and self.bosses and not self.player.dead:
            boss = self.bosses[0]
            if (self.game.input.pressed('interact') and boss.active
                    and self.TAB_CONSOLE.inflate(20, 8).colliderect(self.player.rect)):
                if boss.mute(self.active_tab):
                    self.game.audio.play_sfx('ui_confirm.wav')
                    self._show_banner('Pestaña silenciada: ¡un golpe de espada!')
                else:
                    self._show_banner('Busca el indicador de sonido; Q/E elige, W silencia tras el ataque')
            return
        if self.level_id == 'whatsapp' and self.stage == len(self.nodes) and self.bosses and not self.player.dead:
            boss = self.bosses[0]
            if (boss.active and boss.original_ready and not boss.verified and self.game.input.held('interact')
                    and self.FAMILY_CONSOLE.inflate(20, 8).colliderect(self.player.rect)):
                self.family_read += self.frame_dt
                if self.family_read >= self.VERIFY_TIME and boss.verify():
                    self.family_read = 0.0
                    self.game.audio.play_sfx('ui_confirm.wav')
                    self._show_banner('Original verificado: rompe dos reenvíos con la espada')
            else:
                self.family_read = 0.0
            return
        if self.player.dead or self.stage >= len(self.nodes):
            return
        node = self.nodes[self.stage]
        near = node.rect.inflate(self.NODO_ALCANCE, self.NODO_ALCANCE).colliderect(self.player.rect)
        inp = self.game.input
        if self.level_id == 'missing':
            if near and inp.pressed('interact') and self.echo is None:
                self.echo = (self.player.rect.copy(), self.time+self.ECO_TIEMPO)
                self._clear_gate(self.stage)
            if self.echo:
                if self.player.rect.left > (self.stage+1)*640+16:
                    self._complete_node()
                elif self.time >= self.echo[1]:
                    col = (self.stage+1)*40
                    # Evita encerrar a Pix al expirar el recuerdo.
                    if self.player.rect.right > col*16:
                        self.player.rect.right = col*16
                        self.player.pos.x = self.player.rect.x
                    for row in range(18):
                        self.tilemap.layers['solid'][row][col] = True
                    self.echo = None
                    self._show_banner('Eco disipado. Vuelve a la runa')
            return
        if not near:
            self.read_progress = 0.0
            return
        if self.level_id == 'whatsapp':
            if inp.held('interact'):
                self.read_progress += self.frame_dt
                if self.read_progress >= self.READ_TIME:
                    self._complete_node()
            else:
                self.read_progress = 0.0
        elif self.level_id == 'sandbox':
            if inp.pressed('interact'):
                if self.pulse_phase == 'safe':
                    self._complete_node()
                else:
                    self._show_banner('Espera al pulso verde')
        elif self.level_id == 'youtube':
            if self.stage == 1 and self.ad_started is None:
                self.ad_started = self.time
            if inp.pressed('interact'):
                if self.active_tab != self.stage % 3:
                    self._show_banner(f'Q/E: activa la pestaña {self.stage % 3 + 1}')
                elif self.stage == 1 and self.time-self.ad_started < self.AD_TIME:
                    self._show_banner('Anuncio: espera cinco segundos para omitir')
                else:
                    self._complete_node()
        elif inp.pressed('interact'):
            self._complete_node()

    @property
    def pulse_phase(self):
        phase = self.time % self.PULSE_PERIOD
        return 'safe' if phase < 1.6 else 'warn' if phase < 2.5 else 'active'

    def _hazards(self):
        super()._hazards()
        if self.level_id in ('whatsapp', 'youtube') and any(b.active for b in self.bosses):
            return
        if self.level_id in ('sandbox', 'whatsapp', 'youtube') and self.pulse_phase == 'active':
            for lane in self.signal_lanes:
                if lane.colliderect(self.player.rect):
                    self._hurt(1, lane.centerx)

    @property
    def signal_lanes(self):
        return [pygame.Rect(col*16, 208, 32, 80) for col in (34, 74, 114, 154)]

    def update(self, dt):
        self.frame_dt = max(0, dt)
        if self.game.scenes.top is not self:
            return
        if self.level_id == 'youtube':
            change = int(self.game.input.pressed('next_glitch'))-int(self.game.input.pressed('prev_glitch'))
            self.active_tab = (self.active_tab+change) % 3
            # La consola actual siempre conserva apoyos; el resto cambia con la pestaña.
            for row, col, tile in self.tab_platforms:
                section = min(3, col//40)
                self.tilemap.layers['platforms'][row][col] = tile if section == self.stage or section % 3 == self.active_tab else None
        family_before = next((b.state for b in self.bosses if isinstance(b, FamilyGroup)), None)
        ghost_before = next((b.state for b in self.bosses if isinstance(b, GhostTab)), None)
        super().update(dt)
        if self.game.scenes.top is not self or self.player.dead:
            return
        if self.level_id == 'youtube' and self.stage == len(self.nodes) and self.bosses:
            boss = self.bosses[0]
            if not boss.active and self.player.rect.x >= 2500:
                self.camera.bounds = pygame.Rect(2400, 0, 480, self.tilemap.height)
                self.camera.update(self.player.rect,0,snap=True)
                from niveles._14_youtube.cinematicas.ghost_intro_scene import GhostIntroScene
                if GhostIntroScene.ENTRY_FLAG not in self.game.save['flags']:
                    self.game.scenes.push(GhostIntroScene(self.game,self,boss))
                    return
                self._start_ghost_boss()
            elif boss.active and boss.state != ghost_before and boss.state != 'muted':
                self.game.audio.play_sfx('castle_signal.wav' if boss.state == 'warn' else 'offline_charge.wav' if boss.state == 'attack' else 'ui_confirm.wav')
        if self.level_id == 'whatsapp' and self.stage == len(self.nodes) and self.bosses:
            boss = self.bosses[0]
            if not boss.active and self.player.rect.x >= 2500:
                self.camera.bounds = pygame.Rect(2400, 0, 480, self.tilemap.height)
                self.camera.update(self.player.rect, 0, snap=True)
                from niveles._13_whatsapp.cinematicas.family_intro_scene import FamilyIntroScene
                if FamilyIntroScene.ENTRY_FLAG not in self.game.save['flags']:
                    self.game.scenes.push(FamilyIntroScene(self.game, self, boss))
                    return
                self._start_family_boss()
            elif boss.active and boss.state != family_before:
                self.game.audio.play_sfx('castle_signal.wav' if boss.state == 'warn' else 'offline_charge.wav' if boss.state == 'attack' else 'ui_confirm.wav')
        if self.level_id == 'explorer' and self.game.input.pressed('interact'):
            for node in self.nodes[self.stage:self.stage+1]:
                decoy = node.rect.move(-72, 48)
                if decoy.inflate(24, 16).colliderect(self.player.rect):
                    self._show_banner('Acceso directo vacío. Sigue la carpeta de la ruta')
        if self.level_id == 'root' and self.stage == len(self.nodes) and self.bosses:
            boss = self.bosses[0]
            if self.player.rect.x >= 2500:
                if not boss.active:
                    boss.activate()
                    self.final_started = True
                    for row in range(18):
                        self.tilemap.layers['solid'][row][150] = True
                    self._show_banner('Su clic se fija antes del golpe. ¡Esquiva y ataca!')
                self.camera.bounds = pygame.Rect(2400, 0, 480, self.tilemap.height)
                self.update_clock += dt
                if self.update_clock >= self.UPDATE_LIMIT:
                    self.update_clock = 0
                    self._hurt(s.VIDA_MAXIMA, boss.rect.centerx)

    def _start_ghost_boss(self):
        self.bosses[0].activate()
        self.camera.bounds = pygame.Rect(2400,0,480,self.tilemap.height)
        for row in range(18):self.tilemap.layers['solid'][row][150] = True
        self._show_banner('Q/E: pestaña que suena; W en SILENCIAR tras esquivar')
        self.game.audio.play_music('offline_boss.wav')

    def _start_family_boss(self):
        self.bosses[0].activate()
        self.camera.bounds = pygame.Rect(2400, 0, 480, self.tilemap.height)
        for row in range(18):self.tilemap.layers['solid'][row][150] = True
        self._show_banner('Mantén W en ORIGINAL; después golpea al Grupo Familiar')
        self.game.audio.play_music('notepad_boss.wav')

    def _arena(self, *, introductions_only=False):
        return False

    def _combat(self, dt):
        self.act1_defeats = [(enemy,remaining-dt) for enemy,remaining in self.act1_defeats if remaining>dt]
        super()._combat(dt)

    def _on_enemy_killed(self, enemy):
        if isinstance(enemy,(SealWarden,EraserDrone)):
            self.act1_defeats.append((enemy,self.ACT1_DEFEAT_TIME))
            self.game.audio.play_sfx('shatter.wav' if isinstance(enemy,EraserDrone) else 'glitch_clip.wav')
            return
        if isinstance(enemy, GhostTab):
            self.bosses.remove(enemy)
            for row in range(18):self.tilemap.layers['solid'][row][150] = None
            self.word_done = True
            if 'youtube_boss_done' not in self.game.save['flags']:
                self.game.save['flags'].append('youtube_boss_done')
            save.write(self.game.save)
            self._play_level_music()
            self.game.audio.play_sfx('checkpoint.wav')
            self.particles.emit(enemy.rect.center, 3 if self.game.reduce_effects else 16,
                                ('#F788A7', '#C4C5F8', '#FFE3A2'), speed=45, life=.5)
            self._show_banner('Reproducción detenida. La salida está abierta')
            return
        if isinstance(enemy, FamilyGroup):
            self.bosses.remove(enemy)
            for row in range(18):self.tilemap.layers['solid'][row][150] = None
            self.word_done = True
            if 'whatsapp_boss_done' not in self.game.save['flags']:
                self.game.save['flags'].append('whatsapp_boss_done')
            save.write(self.game.save)
            self._play_level_music()
            self.game.audio.play_sfx('checkpoint.wav')
            self._show_banner('Grupo silenciado. La salida está abierta')
            self.particles.emit(enemy.rect.center, 3 if self.game.reduce_effects else 16,
                                ('#85DDB6', '#67DFFD', '#FFE3A2'), speed=45, life=.5)
            return
        if isinstance(enemy, CursorBoss):
            self.bosses.remove(enemy)
            for row in range(18):
                self.tilemap.layers['solid'][row][150] = None
            self.word_done = True
            self._show_banner('Acceso revocado. La salida es tuya')
            if 'root_done' not in self.game.save['flags']:
                self.game.save['flags'].append('root_done')
                self.game.save['endings'].append('home')
            save.write(self.game.save)
            return
        super()._on_enemy_killed(enemy)

    def _go(self, target):
        if not self.word_done:
            self._show_banner('Completa las pruebas antes de salir')
            return
        flag = f'{self.level_id}_done'
        if flag not in self.game.save['flags']:
            self.game.save['flags'].append(flag)
        save.write(self.game.save)
        if self.level_id == 'root':
            from general.scenes.credits_scene import CreditsScene
            from general.scenes.title_scene import TitleScene
            self.game.save['level'] = 'desktop'
            save.write(self.game.save)
            self.game.scenes.replace(TitleScene(self.game))
            self.game.scenes.push(CreditsScene(self.game))
            return
        super()._go(target)

    def draw_presentation(self, surface):
        if self.campaign_art is None:
            from general.world.campaign_art import CampaignArt
            self.campaign_art = CampaignArt(self.game.assets, self.game.save['character'])
        self.campaign_art.draw(surface, self)
        self.last_frame = pygame.transform.scale(surface, (480, 270))
        return True
