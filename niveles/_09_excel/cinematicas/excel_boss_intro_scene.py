"""Despertar de #REF: ruptura, columnas de recálculo y combate detenido hasta el cierre."""
from niveles._09_excel import config as cfg
import pygame
from general.core import save
from niveles._06_bloc.cinematicas.notepad_cinematic_scene import NotepadCinematicScene
from niveles._09_excel.cinematicas.excel_entry_scene import ExcelEntryScene
from niveles._09_excel.arte.excel_art import ExcelArt


class ExcelBossIntroScene(NotepadCinematicScene):
    BACKGROUND=ExcelEntryScene.BACKGROUND
    ENTRY_FLAG='excel_ref_intro'
    ENTRY_DURATION = cfg.EXCEL_JEFE_INTRODUCCION_ESCENA_ENTRADA_DURACION
    ENTRY_CUES = cfg.EXCEL_JEFE_INTRODUCCION_ESCENA_ENTRADA_SENALES
    SOURCES=(*ExcelEntryScene.SOURCES,*ExcelArt.SOURCES)
    SOUNDS=tuple(dict.fromkeys(name for _,name in ENTRY_CUES))

    def __init__(self,game,level,boss):
        super().__init__(game,level)
        self.boss=boss;self.art=level.word_art;self.actor_cache={}
        self.facing=-1 if level.player.rect.centerx<boss.rect.centerx else 1
        self.columns=boss.attack_columns

    def _finish(self):
        if self.finished:return
        self.finished=True
        if self.flag not in self.game.save['flags']:self.game.save['flags'].append(self.flag)
        save.write(self.game.save)
        self.boss.facing=self.facing;self.boss.activate();self.boss.state='idle'
        self.boss.selected.clear();self.boss.spawned.clear();self.boss.timer.start(self.boss.IDLE)
        self.game.scenes.pop();self.game.audio.play_music(self.level.BOSS_MUSIC)

    def _actor(self,surface):
        time=self.time;scale=surface.get_width()/480
        index=0 if time<2.8 or time>=4.8 else 1 if time<3.8 else 2
        frame=self.art.frames[index];factor=110*scale/self.art.reference
        size=(max(1,round(frame.get_width()*factor)),max(1,round(frame.get_height()*factor)))
        flip=self.facing>0;key=(index,size,flip)
        if key not in self.actor_cache:
            image=pygame.transform.scale(frame,size)
            self.actor_cache[key]=pygame.transform.flip(image,True,False) if flip else image
        pivot=self.art.pivots[index]*factor
        if flip:pivot.x=size[0]-pivot.x
        arrival=max(0,min(1,(time-1.8)/.7))
        if self.game.reduce_effects:arrival=1
        anchor=pygame.Vector2(240,124-85*(1-arrival))*scale
        surface.blit(self.actor_cache[key],(round(anchor.x-pivot.x),round(anchor.y-pivot.y)))

    def _broken_link(self,surface):
        scale=surface.get_width()/480;broken=self.time>=3.8
        color='#A63D52' if broken else '#4CCB82'
        for x,label in ((175,'A1'),(315,'B1')):
            rect=pygame.Rect(round((x-9)*scale),round(184*scale),round(18*scale),round(18*scale))
            surface.fill('#174C31',rect);pygame.draw.rect(surface,color,rect,max(1,round(2*scale)))
            badge=pygame.Rect(round((x-14)*scale),round(168*scale),round(28*scale),round(14*scale))
            surface.fill('#174C31',badge)
            self._label(surface,label,(x,175),10,'#DDF2E4')
        impact=270 if self.facing>0 else 210
        sections=((184,impact-12),(impact+12,306)) if broken else ((184,306),)
        for left,right in sections:
            pygame.draw.line(surface,color,(round(left*scale),round(193*scale)),(round(right*scale),round(193*scale)),max(1,round(2*scale)))
        if broken:
            if self.time<4.2:
                start=302 if self.facing>0 else 178
                route=((start,140),(start,161),(impact,177),(impact,193))
                pygame.draw.lines(surface,'#E59A8D',False,[(round(x*scale),round(y*scale)) for x,y in route],max(1,round(2*scale)))
            progress=max(0,min(1,(self.time-3.8)/.8))
            if self.game.reduce_effects:progress=1
            for index in range(8):
                x=impact+(index%4-1.5)*(5+progress*12);y=193+(index//4*2-1)*progress*16
                pygame.draw.rect(surface,'#E59A8D' if index%2 else '#67D6A1',
                                 (round(x*scale),round(y*scale),max(1,round(2*scale)),max(1,round(2*scale))))

    def _columns(self,surface):
        scale=surface.get_width()/480;active=self.time>=6.8
        surface.fill('#174C31',(round(90*scale),round(50*scale),round(300*scale),round(28*scale)))
        self._label(surface,'RECÁLCULO DE COLUMNAS',(240,64),16,'#DDF2E4')
        for index in range(3):
            rect=pygame.Rect(90+index*112,195,72,26)
            color='#A63D52' if active and index in self.columns else '#B07829' if index in self.columns else '#4CCB82'
            box=pygame.Rect(*(round(v*scale) for v in rect))
            surface.fill('#174C31',box);pygame.draw.rect(surface,color,box,max(1,round(2*scale)))
            self._label(surface,('A','B','C')[index],(rect.centerx,208),14,'#DDF2E4')
            if index not in self.columns:continue
            for y in range(95,191,8):
                for x in (rect.left,rect.right):
                    pygame.draw.line(surface,color,(round(x*scale),round(y*scale)),(round(x*scale),round((y+3)*scale)),max(1,round(scale)))
            if active:
                # La descarga termina sobre la franja del suelo; no oculta la columna segura.
                descent=max(0,min(1,(self.time-6.8)/.4))
                if self.game.reduce_effects:descent=float(self.time>=7.2)
                beam=pygame.Rect(round((rect.centerx-4)*scale),round(100*scale),max(1,round(8*scale)),max(1,round(95*descent*scale)))
                surface.fill('#A63D52',beam)
                pygame.draw.line(surface,'#FFF1CC',beam.midtop,beam.midbottom,max(1,round(2*scale)))
                if descent>=1:pygame.draw.line(surface,'#A63D52',box.bottomleft,box.bottomright,max(1,round(4*scale)))

    def draw_presentation(self,surface):
        background,frozen,_=self._layers(surface.get_size())
        width,height=surface.get_size();scale=width/480;time=self.time;reduced=self.game.reduce_effects
        if time<1.8:
            surface.blit(frozen,(0,0));line='Pix: Ahí termina la hoja.'
        elif time<5.4:
            surface.blit(background,(0,0));self._actor(surface);self._broken_link(surface)
            guard=max(0,min(1,(time-2.8)/.6))
            if reduced:guard=float(guard>=.5)
            self.hands.draw(surface,guard,time,reduced,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(-2+guard*6,-2))
            line='#¡REF!: Referencia inválida. Acceso denegado.'
        elif time<8.8:
            surface.blit(background,(0,0));self._columns(surface)
            self.hands.draw(surface,float(time>=6.8),time,reduced,bottom=.87,
                            roots=((.025,1.13),(.98,1.13)),angles=(4,-2))
            line='Pix: ¡El suelo también se está recalculando!'
        elif time<10.8:
            surface.blit(background,(0,0))
            surface.fill('#174C31',(round(90*scale),round(60*scale),round(300*scale),round(32*scale)))
            self._label(surface,'REFERENCIAS ABIERTAS',(240,77),17,'#DDF2E4')
            for index,name in enumerate(('A1','B1','C1')):
                rect=pygame.Rect(round((99+index*104)*scale),round(111*scale),round(74*scale),round(48*scale))
                surface.fill('#174C31',rect);pygame.draw.rect(surface,'#4CCB82',rect,max(1,round(2*scale)))
                self._label(surface,name,(136+index*104,132),15,'#DDF2E4')
                self._label(surface,'?',(136+index*104,150),12,'#F3CE61')
            image=self._layers(surface.get_size())[2][0]
            dest=image.get_rect(topright=(round(width*.98),round(height*.51)))
            surface.blit(image,dest)
            line='Cursor: Esquiva. Después conecta dos celdas.'
        else:
            surface.blit(frozen,(0,0));line='Pix: Entonces cambiaremos el resultado.'
        surface.fill('#080E1B',(0,0,width,round(18*scale)))
        surface.fill('#080E1B',(0,round(235*scale),width,round(35*scale)))
        self._label(surface,line,(240,249),12)
        self._label(surface,'Esc / Start: omitir',(422,264),8,'#9FB7C9')
        return True
