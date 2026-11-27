"""Mazmorra de sellos: altura, Clip y carceleros que persiguen recuerdos."""
from general.scenes.campaign_scene import CampaignScene
from niveles._03_mazmorra import config as cfg
from niveles._03_mazmorra.enemigos.seal_warden import SealWarden


class DungeonScene(CampaignScene):
    ECO_TIEMPO = cfg.ECO_TIEMPO
    NODO_ALCANCE = cfg.NODO_ALCANCE
    def _load(self):
        super()._load()
        self.seal_bursts = {}
        from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
        if 'missing_entry_cinematic' not in self.game.save['flags']:
            for path in BackstageCinematicScene.SOURCES:self.game.assets.image(path)
            for name in BackstageCinematicScene.SOUNDS:self.game.assets.sound(f'sounds/{name}')

    def on_enter(self):
        from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
        self.game.save['level'] = self.level_id
        from general.core import save
        save.write(self.game.save)
        if 'missing_entry_cinematic' not in self.game.save['flags'] and 'missing_done' not in self.game.save['flags']:
            self.game.scenes.push(BackstageCinematicScene(self.game,self,'missing'))

    def _combat(self,dt):
        for enemy in self.enemies:
            if isinstance(enemy,SealWarden):enemy.decoy = self.echo[0] if self.echo else None
        super()._combat(dt)

    def _complete_node(self):
        if self.stage<len(self.nodes):
            self.seal_bursts[self.stage] = self.time
        super()._complete_node()
