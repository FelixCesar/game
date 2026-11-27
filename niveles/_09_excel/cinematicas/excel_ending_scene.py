"""#REF vuelve a ser celdas; la hoja restaurada entrega la salida al escritorio."""
from niveles._09_excel import config as cfg
from itertools import combinations
from types import SimpleNamespace
import pygame
from niveles._08_word.cinematicas.word_ending_scene import WordEndingScene
from niveles._09_excel.cinematicas.excel_entry_scene import ExcelEntryScene
from niveles._09_excel.jefes.ref_cell import RefCell


class ExcelEndingScene(WordEndingScene):
    BACKGROUND=ExcelEntryScene.BACKGROUND
    SAVE_FLAG='excel_defeat'
    EXIT_FLAG='excel_exit'
    SAVE_DURATION = cfg.EXCEL_CIERRE_ESCENA_GUARDADO_DURACION
    EXIT_DURATION = cfg.EXCEL_CIERRE_ESCENA_SALIDA_DURACION
    SAVE_CUES = cfg.EXCEL_CIERRE_ESCENA_GUARDADO_SENALES
    EXIT_CUES = cfg.EXCEL_CIERRE_ESCENA_SALIDA_SENALES
    SOURCES=ExcelEntryScene.SOURCES
    SOUNDS=tuple(dict.fromkeys(name for _,name in SAVE_CUES+EXIT_CUES))

    def __init__(self,game,level,*,exiting=False,boss=None):
        super().__init__(game,level,exiting=exiting)
        self.defeated=boss;self.exit_tiles={}
        values=RefCell.VALUES[-1];self.repaired_total=RefCell.TOTALS[-1]
        pair=next(pair for pair in combinations(range(3),2) if sum(values[i] for i in pair)==self.repaired_total)
        self.repaired_values=tuple(values[i] for i in pair)
        self.repaired_names=tuple(('A1','B1','C1')[i] for i in pair)

    def _actor(self,surface,index=3,breakup=0):
        scale=surface.get_width()/480;factor=112*scale/self.art.reference
        frame=self.art.frames[3];pivot=self.art.pivots[3]
        anchor=pygame.Vector2(300,114)*scale
        if self.game.reduce_effects:breakup=float(breakup>=.5)
        if breakup:
            for number in range(9):
                if breakup<(number+1)/10:continue
                x=198+number%3*32;y=90+number//3*24
                rect=pygame.Rect(round(x*scale),round(y*scale),round(27*scale),round(18*scale))
                surface.fill('#174C31',rect);pygame.draw.rect(surface,'#4CCB82',rect,max(1,round(scale)))
                self._label(surface,f'{chr(65+number%3)}{number//3+1}',(x+13,y+9),8,'#DDF2E4')
        if breakup>=1:return
        entries=self.pieces if breakup else ((frame,frame.get_rect()),)
        for number,(image,rect) in enumerate(entries):
            key=(surface.get_size(),number,bool(breakup))
            if key not in self.actor_cache:
                self.actor_cache[key]=pygame.transform.scale(image,(max(1,round(rect.w*factor)),max(1,round(rect.h*factor))))
            delay=(number%9)*.018 if breakup else 0
            progress=max(0,min(1,(breakup-delay)/(1-delay)))
            original=anchor+(pygame.Vector2(rect.topleft)-pivot)*factor
            target=pygame.Vector2(198+number%3*32,90+(number//3)%3*24)*scale
            position=original.lerp(target,progress)
            image=self.actor_cache[key]
            if progress:
                image=image.copy();image.set_alpha(round(255*(1-progress)))
            surface.blit(image,(round(position.x),round(position.y)))

    @staticmethod
    def _restored_core(surface):
        scale=surface.get_width()/480
        points=((240,20),(246,28),(240,36),(234,28))
        points=[(round(x*scale),round(y*scale)) for x,y in points]
        pygame.draw.polygon(surface,'#4CCB82',points)
        pygame.draw.lines(surface,'#DDF2E4',True,points,max(1,round(scale)))

    def _result(self,surface):
        scale=surface.get_width()/480
        for index,(name,value) in enumerate(zip(self.repaired_names,self.repaired_values)):
            x=130+index*220
            rect=pygame.Rect(round((x-34)*scale),round(91*scale),round(68*scale),round(43*scale))
            surface.fill('#174C31',rect);pygame.draw.rect(surface,'#4CCB82',rect,max(1,round(2*scale)))
            self._label(surface,name,(x,101),10,'#DDF2E4')
            self._label(surface,str(value),(x,121),16,'#F3CE61')
            route=((x,134),(x,150),(240,150),(240,165))
            pygame.draw.lines(surface,'#4CCB82',False,[(round(a*scale),round(b*scale)) for a,b in route],max(1,round(2*scale)))
        panel=pygame.Rect(round(171*scale),round(165*scale),round(138*scale),round(35*scale))
        surface.fill('#174C31',panel);pygame.draw.rect(surface,'#4CCB82',panel,max(1,round(2*scale)))
        self._label(surface,f'{self.repaired_values[0]} + {self.repaired_values[1]} = {self.repaired_total}',(240,183),18,'#DDF2E4')
        title=pygame.Rect(round(105*scale),round(52*scale),round(270*scale),round(25*scale))
        surface.fill('#174C31',title)
        self._label(surface,'REFERENCIAS RESTAURADAS',(240,65),15,'#DDF2E4')

    def _defeat(self,surface,background,frozen):
        time=self.time
        if time<1.4:
            surface.blit(frozen,(0,0))
            if self.defeated:
                actor=SimpleNamespace(rect=self.defeated.rect,facing=self.defeated.facing,
                                      flash=SimpleNamespace(active=True),state='stagger')
                self.art._boss(surface,actor,self.level.camera.offset,surface.get_width()/480)
            return 'Pix: La fórmula ya no falla.'
        if time<4.8:
            surface.blit(background,(0,0))
            self._actor(surface,breakup=max(0,min(1,(time-2.1)/2.3)))
            self.hands.draw(surface,.5,time,self.game.reduce_effects,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(2,-2))
            return '#¡REF!: No queda... ningún error.'
        if time<7.6:
            surface.blit(background,(0,0));self._restored_core(surface);self._result(surface)
            return 'Pix: Esta vez las cuentas sí cuadran.'
        surface.blit(frozen,(0,0))
        return 'Cursor: La salida vuelve a responder.'

    def _leave(self,surface,background):
        time=self.time;size=surface.get_size();width,height=size;scale=width/480
        if size not in self.exit_tiles:
            if len(self.exit_tiles)>=2:self.exit_tiles.clear()
            repaired=background.copy();self._restored_core(repaired);tiles=[]
            for row in range(6):
                for col in range(8):
                    left=round(col*width/8);top=round(row*height/6)
                    rect=pygame.Rect(left,top,round((col+1)*width/8)-left,round((row+1)*height/6)-top)
                    delay=(abs(col-3.5)/3.5+abs(row-2.5)/2.5)*.35
                    tiles.append((rect,repaired.subsurface(rect),delay))
            self.exit_tiles[size]=(repaired,tiles)
        repaired,tiles=self.exit_tiles[size]
        desktop=self.desktop_frame
        if desktop.get_size()!=size:desktop=pygame.transform.scale(desktop,size)
        surface.blit(desktop,(0,0))
        progress=max(0,min(1,(time-1.6)/3))
        if self.game.reduce_effects:progress=float(progress>=.5)
        if progress<1:
            for rect,image,delay in tiles:
                gone=max(0,min(1,(progress-delay)/.25))
                if gone>=1:continue
                if gone:
                    image=image.copy();image.set_alpha(round(255*(1-gone)))
                surface.blit(image,rect)
                if 0<gone<1:pygame.draw.rect(surface,'#4CCB82',rect,max(1,round(scale)))
        if time<4.95:
            lower=max(0,min(1,(time-4)/.9))
            if self.game.reduce_effects:lower=float(time>=4.7)
            self.hands.draw(surface,progress,time,self.game.reduce_effects,bottom=.87,
                            roots=((.025,1.13+lower*.6),(.98,1.13+lower*.6)),angles=(2+progress*5,-2))
        if time<1.6:return 'Pix: Esta vez, el camino se sostiene.'
        if time<4.7:return 'Pix: Vamos. Antes de que vuelvan a cambiarlo.'
        return 'Cursor: Una puerta menos.'
