"""El intento de salida se convierte en el duelo final, sin pasillo de trámites."""
import pygame
from general.core import save
from general.scenes.level_scene import LevelScene
from general.world.tilemap import Tilemap,MapObject
from niveles._15_umbral.jefes.threshold_cursor import ThresholdCursor


class ThresholdScene(LevelScene):
    def __init__(self,game,level_id='root'):super().__init__(game,level_id)

    def _create_tilemap(self):
        layers={name:[[None]*30 for _ in range(17)] for name in ('solid','platforms','hazards','glitch_walls')}
        for row in range(17):
            for col in (0,29):layers['solid'][row][col]=True
            if row>=13:layers['solid'][row]=[True]*30
        return Tilemap(30,17,layers,[MapObject('player_spawn','',pygame.Rect(75,194,10,14))])

    def _load(self):
        super()._load();self.threshold_art=None;self.defeat_time=0
        self.cursor=ThresholdCursor();self.word_done='root_done' in self.game.save['flags']
        if not self.word_done:
            self.enemies.append(self.cursor)
            if 'threshold_v1_betrayal' in self.game.save['flags']:self.cursor.activate()
        self._show_banner('EL UMBRAL')

    def on_enter(self):
        self.game.save['level']='root';save.write(self.game.save)
        if self.word_done and not self._home_complete():self._show_ending()
        elif not self.word_done and 'threshold_v1_betrayal' not in self.game.save['flags']:
            from niveles._15_umbral.cinematicas.threshold_betrayal_scene import ThresholdBetrayalScene
            self.game.scenes.push(ThresholdBetrayalScene(self.game,self))

    def _home_complete(self):
        return 'threshold_v1_home' in self.game.save['flags'] or 'home' in self.game.save['endings']

    def _show_ending(self):
        if self.game.scenes.top is self and not self._home_complete():
            from niveles._16_regreso.cinematicas.homecoming_scene import HomecomingScene
            self.game.scenes.push(HomecomingScene(self.game,self))

    def start_duel(self):
        self.cursor.activate();self._show_banner('Esquiva el aviso; golpea cuando Cursor pierda el control')
        self.game.audio.play_music('offline_boss.wav')

    def _puzzles(self):
        if self.word_done and self.defeat_time>=1 and self.game.input.pressed('interact'):
            self._go('credits')

    def _combat(self,dt):
        before=self.cursor.state
        super()._combat(dt)
        if self.cursor.active and self.cursor.state!=before:
            self.game.audio.play_sfx('castle_signal.wav' if self.cursor.state=='warn' else
                                     'offline_charge.wav' if self.cursor.state=='attack' else 'ui_back.wav')

    def _on_enemy_killed(self,enemy):
        if enemy is self.cursor:
            self.word_done=True;enemy.active=False;enemy.damage=0
            if 'root_done' not in self.game.save['flags']:self.game.save['flags'].append('root_done')
            save.write(self.game.save);self.game.audio.play_sfx('shatter.wav')
            self._show_banner('Cursor contenido. El umbral vuelve a ser tuyo')
            self._show_ending()
        else:super()._on_enemy_killed(enemy)

    def update(self,dt):
        if self.game.scenes.top is not self:return
        super().update(dt)
        if self.game.scenes.top is self and self.word_done:self.defeat_time+=dt

    def _go(self,target):
        if not self.word_done:return
        if not self._home_complete():self._show_ending();return
        from general.scenes.title_scene import TitleScene
        from general.scenes.credits_scene import CreditsScene
        self.game.save['level']='desktop';save.write(self.game.save)
        self.game.scenes.replace(TitleScene(self.game));self.game.scenes.push(CreditsScene(self.game))

    def draw_presentation(self,surface):
        if self.threshold_art is None:
            from niveles._15_umbral.arte.threshold_art import ThresholdArt
            self.threshold_art=ThresholdArt(self.game.assets,self.game.save['character'])
        self.threshold_art.draw(surface,self)
        self.last_frame=pygame.transform.scale(surface,(480,270));return True
