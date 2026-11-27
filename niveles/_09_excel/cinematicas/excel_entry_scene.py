"""Entrada de Excel: referencia rota, conexión subjetiva y ascenso por celdas."""
from niveles._09_excel import config as cfg
import pygame
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from general.ui.pov_arms import PovArms


class ExcelEntryScene(NotepadCinematicScene):
    BACKGROUND='art/cinematicas/excel_instalacion_pov_v1.png'
    ENTRY_FLAG='excel_entry'
    ENTRY_DURATION = cfg.EXCEL_ENTRADA_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.EXCEL_ENTRADA_ESCENA_ENTRADA_SENALES
    SOURCES=(BACKGROUND,*PovArms.SOURCES,'art/escritorio/cursor_fuente_v1.png')
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))

    def _cells(self,surface,*,sheet=False):
        scale=surface.get_width()/480;time=self.time
        repaired=time>=5.8;first=time>=4.8 or (sheet and time<1.1)
        second=repaired or (sheet and time<1.1)
        result=pygame.Rect(187,146,106,34)
        for index,(name,value) in enumerate((('A1',4),('B1',8),('C1',5))):
            rect=pygame.Rect(115+index*92,82,66,38)
            linked=first if index==0 else second if index==2 else False
            color='#4CCB82' if linked else '#A63D52' if index==2 and time>=1.1 else '#759E8A'
            box=pygame.Rect(*(round(v*scale) for v in rect))
            surface.fill('#174C31' if linked else '#E2EFE7',box)
            pygame.draw.rect(surface,color,box,max(1,round(2*scale)))
            self._label(surface,name,(rect.centerx,92),10,'#DDF2E4' if linked else '#52765F')
            self._label(surface,str(value),(rect.centerx,108),16,'#DDF2E4' if linked else '#174C31')
            if index==1:continue
            route=((rect.centerx,rect.bottom),(rect.centerx,134),(result.centerx,134),result.midtop)
            points=[(round(x*scale),round(y*scale)) for x,y in route]
            if linked:
                pygame.draw.lines(surface,color,False,points,max(1,round(2*scale)))
                if not self.game.reduce_effects and not sheet:
                    p=(time*.8+index*.3)%1
                    lengths=[pygame.Vector2(b).distance_to(a) for a,b in zip(points,points[1:])]
                    travel=p*sum(lengths)
                    for a,b,length in zip(points,points[1:],lengths):
                        if travel<=length:
                            point=pygame.Vector2(a).lerp(b,travel/length if length else 0)
                            pygame.draw.rect(surface,'#F3CE61',(round(point.x),round(point.y),max(1,round(3*scale)),max(1,round(3*scale))))
                            break
                        travel-=length
            else:
                for a,b in zip(points,points[1:]):
                    direction=pygame.Vector2(b)-a;length=direction.length()
                    for distance in range(0,round(length),round(7*scale)):
                        start=pygame.Vector2(a)+direction*(distance/length)
                        end=pygame.Vector2(a)+direction*(min(distance+3*scale,length)/length)
                        pygame.draw.line(surface,color,start,end,max(1,round(scale)))
        box=pygame.Rect(*(round(v*scale) for v in result));surface.fill('#174C31',box)
        pygame.draw.rect(surface,'#4CCB82' if second else '#A63D52',box,max(1,round(2*scale)))
        text='9' if second else '4 + ?' if first else '#REF!'
        self._label(surface,text,(result.centerx,result.centery),20,'#DDF2E4' if second else '#E59A8D')

    def _guide_cursor(self,surface):
        image=self._layers(surface.get_size())[2][0]
        progress=max(0,min(1,(self.time-4.8)/.8))
        if self.game.reduce_effects:progress=float(progress>=.5)
        progress=progress*progress*(3-2*progress)
        x=surface.get_width()*(1.05-.24*progress)
        dest=image.get_rect(topleft=(round(x),round(surface.get_height()*.24)))
        surface.blit(image,dest)
        return dest

    def _steps(self,surface):
        scale=surface.get_width()/480
        progress=max(0,min(1,(self.time-7.8)/.7))
        if self.game.reduce_effects:progress=float(progress>=.5)
        for index in range(3):
            p=max(0,min(1,progress*1.5-index*.18))
            if not p:continue
            y=225-index*23+(1-p)*42;half=54-index*11;depth=20-index*3
            points=((240-half,y),(240+half,y),(240+half-10,y-depth),(240-half+10,y-depth))
            points=[(round(x*scale),round(y*scale)) for x,y in points]
            edge=round(7*scale)
            front=(points[0],points[1],(points[1][0],points[1][1]+edge),(points[0][0],points[0][1]+edge))
            pygame.draw.polygon(surface,'#0D3025',front)
            pygame.draw.polygon(surface,'#328F67',points)
            pygame.draw.lines(surface,'#67D6A1',True,points,max(1,round(2*scale)))
            pygame.draw.line(surface,'#DDF2E4',points[0],points[1],max(1,round(scale)))
            self._label(surface,f'A{223-index}',(240,y-depth*.5),10,'#DDF2E4')

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        width,height=surface.get_size();scale=width/480;time=self.time;reduced=self.game.reduce_effects
        if time<2.2:
            surface.fill('#F1F7F2');surface.fill('#217346',(0,18*scale,width,25*scale))
            self._label(surface,'X / referencias_rotas.xlsx',(240,30),14,'#FFFFFF')
            for x in range(23,480,46):pygame.draw.line(surface,'#D6E7DB',(round(x*scale),round(46*scale)),(round(x*scale),round(230*scale)))
            for y in range(46,231,23):pygame.draw.line(surface,'#D6E7DB',(0,round(y*scale)),(width,round(y*scale)))
            self._label(surface,'fx SUMA(A1; C1)',(240,62),13,'#174C31')
            self._cells(surface,sheet=True)
            line='Pix: Hasta aquí me persigue el error.'
        elif time<7.8:
            surface.blit(background,(0,0));self._cells(surface)
            guard=max(0,min(1,(time-2.6)/.8))
            if reduced:guard=float(guard>=.5)
            self.hands.draw(surface,guard,time,reduced,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(-3+guard*7,-2))
            if time>=4.8:self._guide_cursor(surface)
            line='Pix: ¿Todo esto depende de una fórmula?' if time<4.8 else 'Cursor: Une las referencias. Lo demás encontrará su sitio.'
        elif time<9.6:
            surface.blit(background,(0,0));self._steps(surface)
            settle=max(0,min(1,(time-8.5)/.6))
            if reduced:settle=float(settle>=.5)
            self.hands.draw(surface,1-settle,time,reduced,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(4-settle*4,-2))
            line='Pix: No voy a quedarme abajo.'
        else:
            surface.blit(frozen,(0,0));line='Pix: Una celda cada vez.'
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,round(35*scale)))
        self._label(surface,line,(240,249),12)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
