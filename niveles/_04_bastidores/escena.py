"""Los bastidores se borran: rebotes, andamios que ceden y una salida real del mapa."""
from niveles._04_bastidores import config as cfg
import pygame
from general.core import save
from general.scenes.campaign_scene import CampaignScene
from niveles._04_bastidores.enemigos.eraser_drone import EraserDrone


class SandboxScene(CampaignScene):
    CRUMBLE_DELAY = cfg.BASTIDORES_ESCENA_DERRUMBE_ESPERA
    BOUNCE_SPEED = cfg.BASTIDORES_ESCENA_REBOTE_VELOCIDAD
    VOID_SPEED = cfg.BASTIDORES_ESCENA_VACIO_VELOCIDAD
    VOID_MARGIN = cfg.BASTIDORES_ESCENA_VACIO_MARGEN
    RESPAWN_SNAP = cfg.BASTIDORES_ESCENA_REAPARICION_AJUSTE_INMEDIATO

    def _load(self):
        super()._load()
        self.bounce_pads = [o.rect for o in self.tilemap.objects if o.type=='bounce_pad']
        self.fragile_cells = set()
        for obj in self.tilemap.objects:
            if obj.type != 'fragile_section':continue
            for layer in ('solid','platforms'):
                for tile in self.tilemap.tiles_in(layer,obj.rect):
                    if any(abs(tile.centerx-cp.rect.centerx)<64 for cp in self.checkpoints):continue
                    self.fragile_cells.add((layer,tile.y//16,tile.x//16))
        self.crumbling = {}
        self.void_front = self.player.rect.x-self.VOID_MARGIN
        self.escape_started = False
        self.word_done = False
        from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
        for path in BackstageCinematicScene.SOURCES:self.game.assets.image(path)
        for name in BackstageCinematicScene.SOUNDS:self.game.assets.sound(f'sounds/{name}')

    def on_enter(self):
        from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
        self.game.save['level'] = self.level_id
        save.write(self.game.save)
        if 'sandbox_entry_cinematic' not in self.game.save['flags']:
            self.game.scenes.push(BackstageCinematicScene(self.game,self,'sandbox'))

    def _puzzles(self):
        pass

    def mark_crumble(self,cell):
        if cell in self.fragile_cells and cell not in self.crumbling:
            self.crumbling[cell] = self.CRUMBLE_DELAY

    def advance_collapse(self,dt):
        for cell,remaining in list(self.crumbling.items()):
            if remaining<=0:continue
            remaining -= dt
            self.crumbling[cell] = remaining
            if remaining<=0:
                layer,row,col = cell
                self.tilemap.layers[layer][row][col] = None
                self.particles.emit((col*16+8,row*16+8),1 if self.game.reduce_effects else 3,
                                    ('#C7B18D','#886C56','#85C9D2'),speed=20,life=.35)

    def update(self,dt):
        if self.game.scenes.top is not self:return
        previous_x = self.player.rect.x
        super().update(dt)
        if self.game.scenes.top is not self or self.player.dead:return
        player = self.player
        if player.rect.x<previous_x-self.RESPAWN_SNAP:
            self.void_front = player.rect.x-self.VOID_MARGIN
        if player.rect.x>160:self.escape_started = True
        if self.escape_started:
            self.void_front = max(self.void_front+self.VOID_SPEED*dt,player.rect.x-self.VOID_MARGIN)
        if player.rect.left<self.void_front:
            self._hurt(cfg.BASTIDORES_ESCENA_PELIGRO_DANO,self.void_front)
            player.respawn()
            self.void_front = player.rect.x-self.VOID_MARGIN
        feet = pygame.Rect(player.rect.x,player.rect.bottom,player.rect.w,2)
        if player.on_ground:
            if any(pad.colliderect(feet) for pad in self.bounce_pads):
                player.vel.y = self.BOUNCE_SPEED
                player.on_ground = False
                self.game.audio.play_sfx('jump.wav')
            for layer in ('solid','platforms'):
                for tile in self.tilemap.tiles_in(layer,feet):
                    self.mark_crumble((layer,tile.y//16,tile.x//16))
        for enemy in self.enemies:
            if isinstance(enemy,EraserDrone) and enemy.impact:
                rect = enemy.impact.move(0,16)
                for layer in ('solid','platforms'):
                    for tile in self.tilemap.tiles_in(layer,rect):
                        self.mark_crumble((layer,tile.y//16,tile.x//16))
                enemy.impact = None
        self.advance_collapse(dt)
        self.word_done = player.rect.x>=self.tilemap.width-240

    def _hazards(self):
        # Las amenazas son el vacío y los soportes; no se reutilizan los pulsos de terminales.
        from general.scenes.level_scene import LevelScene
        LevelScene._hazards(self)

    def _activate(self,checkpoint):
        super()._activate(checkpoint)
        self.void_front = max(self.void_front,self.player.rect.x-self.VOID_MARGIN)

    def _go(self,target):
        if target=='crash' and self.word_done and 'sandbox_exit_cinematic' not in self.game.save['flags']:
            from general.scenes.backstage_cinematic_scene import BackstageCinematicScene
            self.game.scenes.push(BackstageCinematicScene(self.game,self,'exit'))
            return
        super()._go(target)

    def _draw_supports(self,surface,scale,offset):
        ox,oy = offset
        for layer,row,col in self.crumbling:
            if self.crumbling[(layer,row,col)]<=0:continue
            box = pygame.Rect(round((col*16-ox)*scale),round((row*16-oy)*scale),round(16*scale),round(16*scale))
            if layer=='platforms':box.h = max(1,round(6*scale))
            pygame.draw.rect(surface,'#FFD38B',box,max(1,round(scale)))
        for pad in self.bounce_pads:
            x,y = round((pad.centerx-ox)*scale),round((pad.top-oy)*scale)
            pygame.draw.lines(surface,'#8CE7D7',False,[(x-6*scale,y),(x-4*scale,y-3*scale),(x+4*scale,y-5*scale),(x-4*scale,y-7*scale),(x+6*scale,y-9*scale)],max(1,round(scale)))
    def draw_presentation(self,surface):
        super().draw_presentation(surface)
        scale = surface.get_width()/480
        ox,oy = self.camera.offset
        end = min(surface.get_width(),max(0,round((self.void_front-ox)*scale)))
        if end:
            surface.fill('#070B18',(0,round(57*scale),end,surface.get_height()-round(57*scale)))
            pygame.draw.line(surface,'#E85FC9',(end,round(57*scale)),(end,surface.get_height()),max(1,round(2*scale)))
        surface.fill('#0C1322',(0,0,surface.get_width(),round(57*scale)))
        art = self.campaign_art
        art.label(surface,'Crown Quest / detrás del decorado',(10*scale,6*scale),scale,'#91E8D6',13)
        art.label(surface,'El mundo se borra. Rebota y escapa por el borde.',(10*scale,25*scale),scale,size=10)
        art.label(surface,f'Rebotes verdes / andamios ámbar ceden / VIDA {self.player.hp}',(10*scale,41*scale),scale,size=9)
        self.last_frame = pygame.transform.scale(surface,(480,270))
        return True
