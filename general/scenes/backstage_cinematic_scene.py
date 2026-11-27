"""Prisión, reverso del decorado y borde sin colisión: continuidad del final del Acto 1."""
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene


class BackstageCinematicScene(NotepadCinematicScene):
    BACKGROUND = 'art/campaign/fondos_atlas_v1.png'
    SOURCES = (BACKGROUND,'art/campaign/bastidores_v1.png','art/enemigos/act1_nuevos_v1.png',*NotepadCinematicScene.SOURCES[1:])
    ENTRY_CUES = ((.4,'castle_signal.wav'),(2.6,'intro_scrape.wav'),
                  (5.6,'offline_charge.wav'),(7.8,'land.wav'))
    SOUNDS = tuple(dict.fromkeys([name for _,name in ENTRY_CUES]+['guardian_swing.wav','checkpoint.wav']))

    def __init__(self,game,level,mode):
        super().__init__(game,level)
        self.mode = mode
        self.flag = {'missing':'missing_entry_cinematic','sandbox':'sandbox_entry_cinematic','exit':'sandbox_exit_cinematic'}[mode]
        self.duration = {'missing':8.0,'sandbox':11.0,'exit':8.0}[mode]
        if mode=='missing':self.cues = ((.4,'castle_signal.wav'),(2.6,'guardian_swing.wav'),(5.6,'checkpoint.wav'))
        if mode=='exit':self.cues = ((.4,'castle_signal.wav'),(2.6,'intro_scrape.wav'),(5.6,'offline_charge.wav'))
        source = self.background
        w,h = source.get_size()
        self.dungeon = source.subsurface((0,0,w//2,round(h/3)))
        self.background = self.dungeon if mode=='missing' else game.assets.image('art/campaign/bastidores_v1.png')
        from general.world.act1_enemy_art import Act1EnemyArt
        self.actors = Act1EnemyArt(game.assets)

    def _finish(self):
        if self.finished:return
        self.finished = True
        if self.flag not in self.game.save['flags']:self.game.save['flags'].append(self.flag)
        save.write(self.game.save)
        self.game.scenes.pop()
        if self.mode=='exit':
            from general.scenes.campaign_scene import CampaignScene
            CampaignScene._go(self.level,'crash')
        else:self.level._play_level_music()

    def draw_presentation(self,surface):
        background,frozen,_ = self._layers(surface.get_size())
        scale = surface.get_width()/480
        t,reduced = self.time,self.game.reduce_effects
        surface.blit(background,(0,0))
        if self.mode=='missing':
            if t<2.6:
                for index in range(5):
                    x = (110+index*62)*scale
                    pygame.draw.line(surface,'#6C647F',(x,30*scale),(x,210*scale),max(2,round(5*scale)))
                line = 'Pix: Bajo el castillo… guardaban lo que salió mal.'
            elif t<5.6:
                self.actors.pose(surface,0,1,(255*scale,215*scale),105*scale)
                self.hands.draw(surface,1,t,reduced,bottom=.88,roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
                line = 'Pix: ¿También encerraron los recuerdos?'
            else:
                surface.blit(frozen,(0,0))
                line = 'Pix: Un eco para distraerlos. Clip para cruzar los sellos.'
        elif self.mode=='sandbox':
            if t<2.6:
                panel = pygame.transform.scale(self.dungeon,surface.get_size())
                surface.blit(panel,(0,0))
                line = 'Pix: Al abrir los sellos… activé la limpieza.'
            elif t<5.6:
                p = min(1,(t-2.6)/2)
                if reduced:p = float(p>=.5)
                for index in range(4):
                    x = (index*135-150*p)*scale
                    y = (20-130*p)*scale
                    pygame.draw.rect(surface,'#36374B',(x,y,75*scale,120*scale),max(1,round(3*scale)))
                self.hands.draw(surface,0,t,reduced,bottom=.88,roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
                line = 'Pix: Son decorados. El mundo termina detrás de ellos.'
            elif t<7.8:
                self.actors.pose(surface,1,1,(255*scale,175*scale),85*scale)
                line = 'El sistema de limpieza está borrando lo que queda.'
            else:
                surface.blit(frozen,(0,0))
                line = 'Pix: Los apoyos verdes aún funcionan. ¡Tengo que salir!'
        else:
            if t<2.6:
                surface.blit(frozen,(0,0))
                line = 'Pix: No hay otra habitación. Este es el borde.'
            else:
                p = min(1,(t-2.6)/3)
                if reduced:p = float(p>=.5)
                for index in range(12):
                    rect = pygame.Rect(round(index*40*scale),round((35+index%3*18)*scale),round(42*scale),round(180*p*scale))
                    surface.fill('#080B18',rect)
                    pygame.draw.line(surface,'#8FE2E8',rect.topleft,rect.topright,max(1,round(scale)))
                self.hands.draw(surface,1,t,reduced,bottom=.88,roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
                line = 'Pix: Si aquí termina el juego… tendré que salir de él.'
        width,height = surface.get_size()
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        wide = (self.mode=='missing' and t>=5.6) or (self.mode=='sandbox' and t>=7.8) or (self.mode=='exit' and t<2.6)
        bottom = 240 if wide else 235
        surface.fill('#080E1B',(0,round(bottom*scale),width,height-round(bottom*scale)))
        self._label(surface,line,(240,249),11)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
