"""Excel nativo: metrópolis de celdas, columnas de gráfico y referencias visibles."""
import pygame
from niveles._08_word.arte.word_art import WordArt
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp


class ExcelArt(WordArt):
    SOURCES = ('art/excel/fondo_v2.png','art/excel/ref_fuente_v1.png')
    POSE_PIVOTS = ((177,198),(184,199),(300,199),(179,199))

    @staticmethod
    def draw_selection(layer,rect,time,reduced):
        """Contorno del rango completo: no identifica la respuesta correcta."""
        pygame.draw.rect(layer,'#217346',rect,1)
        phase = 0 if reduced else int(time*7)%6
        for x in range(rect.left+phase,rect.right,6):
            for y in (rect.top,rect.bottom-1):layer.fill('#C7E7D2',(x,y,min(3,rect.right-x),1))
        for y in range(rect.top+phase,rect.bottom,6):
            for x in (rect.left,rect.right-1):layer.fill('#C7E7D2',(x,y,1,min(3,rect.bottom-y)))
        layer.fill('#217346',(rect.right-2,rect.bottom-2,3,3))

    def draw_review_point(self,surface,dest,checkpoint,level,scale):
        x,y = dest.centerx,dest.bottom
        stroke = max(1,round(scale))
        cell = pygame.Rect(round(x-9*scale),round(y-20*scale),round(18*scale),round(20*scale))
        pygame.draw.rect(surface,'#E2EFE7',cell)
        pygame.draw.rect(surface,'#217346' if checkpoint.active else '#769783',cell,max(1,round(2*scale)))
        pygame.draw.line(surface,'#769783',(cell.left+scale,cell.top+5*scale),(cell.right-scale,cell.top+5*scale),stroke)
        pygame.draw.line(surface,'#A8C4B1',(x,cell.top+6*scale),(x,cell.bottom-scale),stroke)
        pygame.draw.line(surface,'#A8C4B1',(cell.left+scale,cell.top+12*scale),(cell.right-scale,cell.top+12*scale),stroke)
        if checkpoint.active:
            pygame.draw.lines(surface,'#217346',False,[(x-5*scale,y-8*scale),(x-2*scale,y-5*scale),(x+5*scale,y-13*scale)],max(1,round(2*scale)))
        pygame.draw.rect(surface,'#217346',(cell.right-2*scale,cell.bottom-2*scale,3*scale,3*scale))
        flash = level.checkpoint_flash
        if flash and flash[0]==checkpoint.rect.centerx and not level.game.reduce_effects:
            p = (level.time-flash[1])/.7
            if 0<=p<1:pygame.draw.rect(surface,'#79AD91',cell.inflate(round(p*10*scale),round(p*6*scale)),stroke)
        if checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            font = self.assets.font(None,max(10,round(8*scale)))
            label = font.render('Reaparición activa' if checkpoint.active else 'Punto de reaparición',False,'#E2EFE7')
            left = max(3,min(surface.get_width()-label.get_width()-3,x-label.get_width()/2))
            plate = label.get_rect(topleft=(round(left),round(cell.top-12*scale))).inflate(4*scale,2*scale)
            pygame.draw.rect(surface,'#174C31',plate)
            surface.blit(label,label.get_rect(center=plate.center))

    @staticmethod
    def reference_formula(boss):
        reference=('A1','B1','C1')[min(boss.selected)] if boss.selected else None
        operands=f'{reference}; ?' if reference else 'dos celdas'
        return f'fx SUMA({operands}) = {boss.TOTALS[boss.round]}'

    def _column_warning(self,layer,area,offset,progress):
        area=area.move(-offset[0],-offset[1])
        if not layer.get_rect().colliderect(area.inflate(0,140)):return
        color='#B07829'
        for y in range(area.top-64,area.top,8):
            for x in (area.left,area.right-1):pygame.draw.line(layer,color,(x,y),(x,y+3))
        pygame.draw.line(layer,color,(area.left,area.top-64),(area.right-1,area.top-64),2)
        pygame.draw.line(layer,color,(area.left,area.bottom-1),
                         (area.left+round((area.w-1)*max(0,min(1,progress))),area.bottom-1),2)
        label=self.small.render('!',False,color)
        layer.blit(label,label.get_rect(midbottom=(area.centerx,area.top-66)))

    def _references(self,layer,level,offset):
        boss=next(iter(level.bosses),None)
        if not boss or not boss.active:return
        ox,oy=offset
        if boss.state=='warn':
            progress=1-boss.timer.remaining/boss.WARNING
            for index in boss.attack_columns:
                self._column_warning(layer,pygame.Rect(64+index*112,214,56,10),offset,progress)
        if not boss.can_answer:return
        panel=pygame.Rect(179-ox,148-oy,122,30)
        layer.fill('#174C31',panel);pygame.draw.rect(layer,'#4CCB82',panel,1)
        selected=sorted(boss.selected)
        value=str(boss.VALUES[boss.round][selected[0]]) if selected else '?'
        label=self.font.render(f'{value} + ? = {boss.TOTALS[boss.round]}',False,'#E2EFE7')
        layer.blit(label,label.get_rect(center=panel.center))
        for index in selected:
            cell=next(c for c in level.choices if c.index==index).rect.move(-ox,-oy)
            route=(cell.midtop,(cell.centerx,panel.bottom+10),(panel.centerx,panel.bottom+10),panel.midbottom)
            pygame.draw.lines(layer,'#4CCB82',False,route,2)
            pygame.draw.circle(layer,'#F3CE61',cell.midtop,3)
            if not level.game.reduce_effects:
                distances=[pygame.Vector2(b).distance_to(a) for a,b in zip(route,route[1:])]
                travel=(level.time*.65%1)*sum(distances)
                for a,b,length in zip(route,route[1:],distances):
                    if travel<=length:
                        point=pygame.Vector2(a).lerp(b,travel/length if length else 0)
                        pygame.draw.circle(layer,'#F3CE61',(round(point.x),round(point.y)),2);break
                    travel-=length

    def _paper(self,layer,rect,label='celda'):
        # Las barras comparten la plataforma de un sentido, con su eje visible debajo.
        stem = pygame.Rect(rect.left,rect.top,rect.w,8 if label=='andamio' else min(80,max(16,222-rect.top)))
        pygame.draw.rect(layer,'#217346',stem)
        for y in range(stem.top+8,stem.bottom,12):
            pygame.draw.line(layer,'#319B61',(stem.left+2,y),(stem.right-3,y))
        layer.fill('#DDF2E4',(rect.x,rect.y,rect.w,8))
        pygame.draw.line(layer,'#10502E',rect.topleft,(rect.right-1,rect.top),2)
        if label!='andamio':
            text=self.small.render('GRAFICO',False,'#E2EFE7')
            layer.blit(text,text.get_rect(midtop=(rect.centerx,rect.top+10)))

    def _draw_exit(self,layer,rect,boss):
        layer.fill('#0D3025',rect)
        inner=rect.inflate(-6,-6);layer.fill('#174C31',inner)
        for x in range(inner.left+2,inner.right,6):
            pygame.draw.line(layer,'#2D6E4A',(x,inner.top),(x,inner.bottom-1))
        for y in range(inner.top+2,inner.bottom,6):
            pygame.draw.line(layer,'#2D6E4A',(inner.left,y),(inner.right-1,y))
        pygame.draw.rect(layer,'#4CCB82',rect,2)
        pygame.draw.line(layer,'#DDF2E4',rect.topleft,(rect.right-1,rect.top))
        icon=pygame.Rect(0,0,16,18);icon.center=rect.center
        layer.fill('#174C31',icon.inflate(4,4))
        if boss:
            pygame.draw.arc(layer,'#E59A8D',icon.move(0,-4),0,3.15,2)
            layer.fill('#A63D52',(icon.left,icon.centery-1,16,10))
            pygame.draw.line(layer,'#FFF7E6',(icon.centerx,icon.centery+2),(icon.centerx,icon.centery+5),2)
        else:
            pygame.draw.line(layer,'#DDF2E4',(icon.left,icon.centery),(icon.right-2,icon.centery),3)
            pygame.draw.lines(layer,'#DDF2E4',False,((icon.centerx,icon.top+2),(icon.right-2,icon.centery),(icon.centerx,icon.bottom-2)),3)
        label=self.assets.font(None,9).render('REF' if boss else 'SALIR',False,'#DDF2E4')
        layer.blit(label,label.get_rect(midbottom=(rect.centerx,rect.bottom-5)))

    def _objectives(self,layer,level,offset):
        self._references(layer,level,offset)
        for enemy in level.enemies:
            if isinstance(enemy,CorrectionStamp) and enemy.alive and enemy.state=='warn':
                phase=enemy.time%(enemy.WARNING+enemy.ACTIVE+enemy.REST)
                self._column_warning(layer,enemy.area,offset,phase/enemy.WARNING)
        for gate in level.gates:
            if gate.solved:
                text=self.small.render(f'SUMA({gate.a};{gate.b}) = {gate.total}',False,'#E2EFE7')
                badge=text.get_rect(center=(240,gate.choices[0].rect.y-offset[1]-14)).inflate(14,8)
                layer.fill('#217346',badge);layer.blit(text,text.get_rect(center=badge.center))
                continue
            group = gate.choices[0].rect.unionall([cell.rect for cell in gate.choices[1:]]).move(-offset[0],-offset[1]).inflate(8,6)
            self.draw_selection(layer,group,level.time,level.game.reduce_effects)
            for cell in gate.choices:
                rect=cell.rect.move(-offset[0],-offset[1])
                layer.fill('#E2EFE7',rect)
                pygame.draw.rect(layer,'#217346',rect,2)
                label=self.font.render(str(cell.value),False,'#174C31')
                layer.blit(label,label.get_rect(center=rect.center))
            label=self.small.render(f'SUMA({gate.a};{gate.b}) = ?',False,'#FFF7E6')
            rect=label.get_rect(center=(240,gate.choices[0].rect.y-offset[1]-14)).inflate(10,6)
            layer.fill('#174C31',rect);layer.blit(label,label.get_rect(center=rect.center))

    def _ui(self,surface,level,boss):
        scale=surface.get_width()/480
        ui=pygame.Surface((480,270),pygame.SRCALPHA)
        ui.fill('#217346',(0,0,480,23))
        ui.blit(self.font.render('X   referencias_rotas.xlsx',False,'#FFFFFF'),(8,6))
        ui.fill('#E2EFE7',(0,23,480,17))
        near=next((gate for gate in level.gates if not gate.solved and gate.row*16<level.player.rect.bottom),None)
        formula = self.reference_formula(boss) if boss and boss.active else f'fx  SUMA({near.a};{near.b}) = ?' if near else 'fx  HOJA DE REFERENCIAS'
        ui.blit(self.small.render(formula,False,'#174C31'),(8,26))
        hud=pygame.Surface((145,29),pygame.SRCALPHA)
        hud.fill((18,48,34,235))
        p=level.player
        level.hud.draw(hud,p.hp,level.fragments_collected,level.fragments_total,p.stability.value if p.glitch else None,p.glitch.label if p.glitch else None)
        ui.blit(hud,(6,44))
        message=f'BLOQUEOS {len(level.solved_gates)}/{len(level.gates)} | asciende por filas'
        if boss and boss.active:
            message=f'REF {boss.max_hp-boss.hp}/{boss.max_hp}: '+('Conecta DOS celdas' if boss.can_answer else 'Esquiva y espera')
        elif not boss:
            message='Libro reparado. Salida abierta'
        label=self.small.render(message,False,'#FFF7E6')
        box=label.get_rect(topright=(474,46)).inflate(10,6)
        ui.fill('#174C31',box)
        ui.blit(label,label.get_rect(center=box.center))
        if boss and boss.can_answer:
            ui.fill('#4CCB82',(box.left,box.bottom,round(box.w*boss.timer.remaining/boss.REVIEW),3))
            for choice in level.choices:
                if choice.index in boss.selected:
                    rect=choice.rect.move(-level.camera.offset[0],-level.camera.offset[1])
                    pygame.draw.rect(ui,'#F3CE61',rect,3)
        if boss and boss.active and boss.state in ('warn','cast'):
            warning=self.font.render('#REF! Evita las columnas marcadas',False,'#FFF7E6')
            box=warning.get_rect(center=(240,94)).inflate(12,8)
            ui.fill('#89384F',box)
            ui.blit(warning,warning.get_rect(center=box.center))
        if level.banner.active:
            label=self.small.render(level.banner_text,False,'#FFF7E6')
            box=label.get_rect(center=(240,120)).inflate(12,8)
            ui.fill('#174C31',box)
            ui.blit(label,label.get_rect(center=box.center))
        if level._talker_near():
            ui.blit(self.small.render('W / Arriba: leer',False,'#174C31'),(180,150))
        ui.fill('#E2EFE7',(0,80,16,175))
        pygame.draw.line(ui,'#82AC91',(15,80),(15,254))
        oy=level.camera.offset[1]
        for world_y in range(((oy+80)//64)*64,oy+255,64):
            y=world_y-oy
            if y<80:continue
            row=self.assets.font(None,9).render(str(world_y//16+1),False,'#52765F')
            ui.blit(row,row.get_rect(center=(7,y)))
            pygame.draw.line(ui,'#B2CEBB',(0,y+8),(15,y+8))
        ui.fill('#E2EFE7',(0,255,480,15))
        ui.blit(self.small.render('Espacio/A: salto | X/J: conectar celda | Abajo+salto: bajar',False,'#174C31'),(8,258))
        surface.blit(pygame.transform.scale(ui,surface.get_size(),self.overlay),(0,0))
