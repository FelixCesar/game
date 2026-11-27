"""Word: páginas móviles y combate de erratas contra el Autocorrector."""
from niveles._08_word import config as cfg
import pygame
import settings as s
from general.core import save
from general.core.timer import Timer
from general.scenes.level_scene import LevelScene
from niveles._08_word.arte.word_platforms import MovingPage, WordTilemap, move_pages
from general.entities.entity import Entity
from niveles._08_word.jefes.autocorrector import Autocorrector

class WordScene(LevelScene):
    BOSS_MUSIC = cfg.WORD_ESCENA_JEFE_MUSICA
    CHOICE_COOLDOWN = cfg.WORD_ESCENA_ELECCION_RECARGA

    def __init__(self, game, level_id: str='word') -> None:
        super().__init__(game, level_id)

    def _load(self):
        super()._load()
        self.word_art = None
        self.pages = [MovingPage(obj) for obj in self.tilemap.objects if obj.type == 'moving_page']
        self.tilemap = WordTilemap(self.tilemap, self.pages)
        self.choices = []
        for obj in self.tilemap.objects:
            if obj.type == 'word_choice':
                choice = Entity(*obj.rect)
                choice.index = int(obj.properties['index'])
                self.choices.append(choice)
        self.choices.sort(key=lambda choice: choice.index)
        if [choice.index for choice in self.choices] != [0, 1, 2]:
            raise ValueError('Word requiere tres opciones ordenadas del 0 al 2')
        self.choice_timer = Timer(self.CHOICE_COOLDOWN)
        self.revisions = getattr(self,'revisions',set())
        self.seals = []
        for obj in self.tilemap.objects:
            if obj.type == 'revision_seal':
                seal=Entity(*obj.rect)
                seal.gate_col=int(obj.properties['gate_col'])
                seal.key=int(obj.properties['seal_id'])
                self.seals.append(seal)
                if seal.key in self.revisions:
                    self._erase_revision(seal)

    def _erase_revision(self,seal):
        self.revisions.add(seal.key)
        for row in range(14):
            self.tilemap.layers['solid'][row][seal.gate_col]=None

    def restart(self):
        self.revisions=set()
        super().restart()

    def _move_pages(self,dt):
        move_pages(self.pages,self.player,dt * cfg.MULTIPLICADOR_VELOCIDAD_PLATAFORMAS)

    def update(self, dt: float) -> None:
        if not self.game.input.pressed('pause'):
            self._move_pages(dt)
            self.choice_timer.update(dt)
        boss = next(iter(self.bosses), None)
        before = boss.state if boss else None
        super().update(dt)
        if boss and boss.active and (boss.state != before):
            if boss.state == 'warn':
                self.game.audio.play_sfx('castle_signal.wav')
            elif boss.state == 'cast':
                self.game.audio.play_sfx('offline_charge.wav')

    def _puzzles(self):
        for seal in self.seals:
            if seal.key not in self.revisions and self._sword_hits(seal):
                self._erase_revision(seal)
                self._show_banner('Parrafo corregido. Paso desbloqueado')
                self.game.audio.play_sfx('ui_confirm.wav')
        boss = next(iter(self.bosses), None)
        if not boss or not boss.active or (not boss.alive) or self.choice_timer.active:
            return
        for choice in self.choices:
            if not self._sword_hits(choice):
                continue
            self.choice_timer.start()
            if not boss.can_answer:
                self._show_banner('Esquiva primero. Espera la ventana de revision')
                break
            if choice.index == boss.typo_index:
                boss.submit_typo()
                self._show_banner(f'Errata {boss.max_hp - boss.hp}/{boss.max_hp}. La corrección falla.')
                self.game.audio.play_sfx('ui_confirm.wav')
                self.particles.emit(choice.rect.center, 1 if self.game.reduce_effects else 6, ((99, 236, 237), (255, 241, 204)), speed=25, life=0.3)
            else:
                boss.reject_word()
                self._show_banner('Palabra correcta: el Autocorrector te ha detectado')
                self.game.audio.play_sfx('ui_back.wav')
            break

    def _on_enemy_killed(self, enemy):
        super()._on_enemy_killed(enemy)
        if isinstance(enemy, Autocorrector):
            if 'word_done' not in self.game.save['flags']:
                self.game.save['flags'].append('word_done')
            save.write(self.game.save)
            self._show_banner('Documento liberado. Salida abierta')
            self.game.audio.play_sfx('checkpoint.wav')
            from niveles._08_word.cinematicas.word_ending_scene import WordEndingScene
            from niveles._08_word.enemigos.correction_mark import CorrectionMark
            from niveles._08_word.enemigos.correction_stamp import CorrectionStamp
            enemy.spawned.clear()
            self.enemies = [item for item in self.enemies if not isinstance(item, (CorrectionMark, CorrectionStamp))]
            if (not enemy.alive and not self.player.dead and self.game.scenes.top is self
                    and WordEndingScene.SAVE_FLAG not in self.game.save['flags']):
                self.game.scenes.push(WordEndingScene(self.game, self))

    def _go(self, target: str) -> None:
        from niveles._08_word.cinematicas.word_ending_scene import WordEndingScene
        if target == 'desktop' and WordEndingScene.EXIT_FLAG not in self.game.save['flags']:
            self.game.scenes.push(WordEndingScene(self.game, self, exiting=True))
            return
        super()._go(target)

    def draw_presentation(self, surface: pygame.Surface) -> bool:
        if self.word_art is None:
            from niveles._08_word.arte.word_art import WordArt
            try:
                self.word_art = WordArt(self.game.assets, self.game.save['character'])
            except (OSError, ValueError, pygame.error):
                self.word_art = False
        if self.word_art is False:
            return False
        self.word_art.draw(surface, self)
        self.last_frame = pygame.transform.scale(surface, (s.ANCHO_INTERNO, s.ALTO_INTERNO))
        return True

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        for page in self.pages:
            rect = page.rect.move(-self.camera.offset[0], -self.camera.offset[1])
            surface.fill('#FFF1CC', rect)
            pygame.draw.rect(surface, '#185ABD', rect, 1)
        font=self.game.assets.font(None,12)
        for seal in self.seals:
            rect=seal.rect.move(-self.camera.offset[0],-self.camera.offset[1])
            surface.fill('#287C74' if seal.key in self.revisions else '#89384F',rect)
            text=font.render('BORRAR',False,'#FFF7E6');surface.blit(text,text.get_rect(center=rect.center))
        boss = next(iter(self.bosses), None)
        if boss:
            font = self.game.assets.font(None, 12)
            for choice in self.choices:
                rect = choice.rect.move(-self.camera.offset[0], -self.camera.offset[1])
                surface.fill('#DCE5F2', rect)
                label = font.render(boss.OPTIONS[boss.round][choice.index], False, '#25364B')
                surface.blit(label, label.get_rect(center=rect.center))
