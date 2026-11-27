"""La mano cruza primero; Cursor la aparta y se apropia de la salida."""
from niveles._15_umbral import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._15_umbral.arte.cursor_virus_art import CursorVirusArt


class ThresholdBetrayalScene(NotepadCinematicScene):
    BACKGROUND='art/cinematicas/umbral_habitacion_pov_v1.png'
    SOURCES=(BACKGROUND,*NotepadCinematicScene.SOURCES[1:],CursorVirusArt.SOURCE)
    ENTRY_FLAG='threshold_v1_betrayal'
    ENTRY_DURATION = cfg.UMBRAL_TRAICION_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.UMBRAL_TRAICION_ESCENA_ENTRADA_SENALES
    SOUNDS=tuple(name for _,name in ENTRY_CUES)

    def _finish(self):
        if self.finished:return
        self.finished=True
        if self.flag not in self.game.save['flags']:self.game.save['flags'].append(self.flag)
        save.write(self.game.save);self.game.scenes.pop();self.level.start_duel()

    def progress(self,start,length):
        p=max(0,min(1,(self.time-start)/length))
        return float(p>=.5) if self.game.reduce_effects else p*p*(3-2*p)

    @staticmethod
    def transformation_pose(time):
        return 0 if time<10.4 else 1 if time<12.6 else 2

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        surface.blit(background,(0,0));scale=surface.get_width()/480;t=self.time
        if 8.2<=t<16.2:
            key=('virus_room',surface.get_size())
            if key not in self.scaled:
                darker=background.copy();darker.fill((125,137,159),special_flags=pygame.BLEND_RGB_MULT)
                self.scaled[key]=darker
            surface.blit(self.scaled[key],(0,0))
        art=self.level.threshold_art
        def box(rect):return pygame.Rect(*(round(v*scale) for v in rect))
        def hands(gesture,root=.025,angle=6):
            self.hands.draw(surface,gesture,t,self.game.reduce_effects,bottom=.87,
                            roots=((root,1.13),(.98,1.13)),angles=(angle,-2))
        if t<3:
            hands(0);self._cursor(surface,1,pointing=True)
            line='Pix: La lámpara… Esa es mi habitación.'
        elif t<5.6:
            p=self.progress(3,1.8)
            portal=box((12,18,456,217));pygame.draw.rect(surface,'#8EE6E2',portal,max(1,round(scale)))
            hands(p,.025+.11*p,6+7*p)
            # La punta de la mano entra en el destino antes de que Cursor lo cierre.
            old_clip=surface.get_clip();surface.set_clip(portal)
            for i in range(6):
                surface.fill('#8EE6E2',box((145+i*5,142-i*4,2,2)))
            surface.set_clip(old_clip)
            line='Pix: Puedo tocar mi mesa… Solo un paso más.'
        elif t<8.2:
            p=self.progress(5.6,.8)
            hands(1,.135-.11*p,13-22*p)
            # Cursor invade el trayecto de la muñeca; la mano retrocede al contacto.
            art.cursor_pose(surface,3,((220-75*p)*scale,(132+24*p)*scale),82*scale,-12)
            line='Pix: ¡Cursor! ¿Qué haces?'
        elif t<12.6:
            index=self.transformation_pose(t)
            p=self.progress(8.2,4.4)
            art.virus.draw(surface,index,(244*scale,172*scale),(160+30*p)*scale)
            hands(0,.025,-9)
            line='Cursor: Tú ya has vivido ahí. Ahora me toca a mí.'
            if not self.game.reduce_effects:
                for i in range(5):
                    x=184+i*25;y=83+i*23
                    surface.fill(('#D5F47A','#D885BB','#E8E1EE')[i%3],box((x+int(p*18)*(1 if i%2 else -1),y,9,2)))
        elif t<16.2:
            pose=2 if self.game.reduce_effects else (2,3)[int((t-12.6)*3)%2]
            art.virus.draw(surface,pose,(244*scale,178*scale),194*scale)
            hands(0,.025,-9)
            line='Pix: Nunca fuiste un Cursor…'
        else:
            surface.blit(frozen,(0,0))
            art.virus.draw(surface,4,(335*scale,192*scale),68*scale)
            line='Pix: Te quedarás aquí. No voy a dejarte salir.'
        surface.fill('#080E1B',box((0,0,480,18)))
        surface.fill('#080E1B',box((0,235,480,35)))
        self._label(surface,line,(240,248),10)
        self._label(surface,'Esc / Start: omitir',(419,264),8,'#9FB7C9')
        return True
