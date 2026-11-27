"""Papelera: fuentes originales, restauración nativa y archivos como terreno."""
import math
import pygame
from general.entities.character_art import CHARACTER_STATES,animation_frames,character_frame,draw_character
from niveles._01_pradera.arte.pradera_art import PraderaArt
from niveles._10_papelera.arte.corrupt_file_art import CorruptFileArt
from niveles._10_papelera.jefes.corrupt_file import CorruptFile,FileShard
from general.world.checkpoint_art import draw_exit_sign


class RecycleArt:
    SOURCES=('art/recycle/fondo_v1.png','art/recycle/escenario_fuente_v1.png',*CorruptFileArt.SOURCES)
    RECTS=((0,0,560,440),(570,0,260,440),(850,0,470,440),(1335,0,439,440),
           (70,450,320,437),(500,450,310,437),(880,450,420,437),(1320,450,454,437))

    def __init__(self,assets,character):
        self.assets=assets
        self.background=assets.image(self.SOURCES[0]);source=assets.image(self.SOURCES[1])
        if source.get_size()!=(1774,887) or not source.get_masks()[3]:raise ValueError('Atlas de Papelera incompatible')
        self.frames=[]
        for rect in self.RECTS:
            cell=source.subsurface(rect);bounds=cell.get_bounding_rect(min_alpha=200)
            if not bounds.w:raise ValueError('Objeto vacío de Papelera')
            self.frames.append(cell.subsurface(bounds))
        self.lamps=[]
        for frame in self.frames[4:6]:
            top=frame.subsurface((0,0,frame.get_width(),round(frame.get_height()*.2)))
            self.lamps.append(top.subsurface(top.get_bounding_rect(min_alpha=200)))
        self.animations={state:animation_frames(assets,character,state) for state in CHARACTER_STATES}
        self.font=assets.font(None,13);self.small=assets.font(None,12)
        self.cache={};self.backgrounds={};self.boss_art=CorruptFileArt(assets)
        self.overlay=None

    @staticmethod
    def draw_debris(surface,offset,time,reduced,scale):
        """Pocos restos de papel apagados, detrás de los objetos interactivos."""
        if reduced:return
        for i in range(4):
            x=(i*137+math.sin(time*.7+i)*9-offset[0]*.15)%540-30
            y=78+(i*29+time*7)%92-offset[1]*.1
            rect=pygame.Rect(round(x*scale),round(y*scale),max(1,round(3*scale)),max(1,round(5*scale)))
            pygame.draw.rect(surface,'#687B8D',rect)
            pygame.draw.line(surface,'#8795A2',rect.topleft,(rect.right-1,rect.top),max(1,round(scale)))

    def draw_archive_state(self,surface,archive,level,offset,scale):
        rect=archive.rect.move(-offset[0],-offset[1])
        if not pygame.Rect(0,0,480,270).colliderect(rect.inflate(16,20)):return
        x,y=rect.centerx*scale,(rect.bottom+3)*scale
        stroke=max(1,round(scale))
        if archive.restored:
            pygame.draw.lines(surface,'#87E7C7',False,[(x-4*scale,y),(x-scale,y+3*scale),(x+5*scale,y-4*scale)],stroke)
        elif level.restore_target is archive:
            progress=max(0,min(1,level.restore_progress/level.RESTORE_TIME))
            bar=pygame.Rect(round(x-12*scale),round(y),round(24*scale),max(2,round(3*scale)))
            pygame.draw.rect(surface,'#23364B',bar)
            pygame.draw.rect(surface,'#87E7C7',(bar.x,bar.y,round(bar.w*progress),bar.h))
            if not level.game.reduce_effects:
                for i in range(3):
                    rise=(level.time*18+i*5)%18
                    surface.fill('#87E7C7',(round(x+(i-1)*5*scale),round((rect.top-rise)*scale),stroke,stroke))

    def _sprite(self,surface,index,rect,offset,scale):
        rect=rect.move(-offset[0],-offset[1])
        dest=pygame.Rect(*(round(v*scale) for v in rect))
        if not surface.get_rect().colliderect(dest):return
        key=(index,dest.size)
        if key not in self.cache:
            frame=self.frames[index] if index<8 else self.lamps[index-8]
            self.cache[key]=pygame.transform.scale(frame,dest.size)
        surface.blit(self.cache[key],dest)

    def draw(self,surface,level):
        size=surface.get_size();scale=size[0]/480;ox,oy=level.camera.offset
        if self.overlay is None or self.overlay.get_size()!=size:
            self.overlay=pygame.Surface(size,pygame.SRCALPHA)
        if size not in self.backgrounds:
            if len(self.backgrounds)>=2:self.backgrounds.clear()
            self.backgrounds[size]=pygame.transform.scale(self.background,size)
        shift=round(ox*.08*scale)%size[0]
        surface.blit(self.backgrounds[size],(-shift,0));surface.blit(self.backgrounds[size],(size[0]-shift,0))
        self.draw_debris(surface,(ox,oy),level.time,level.game.reduce_effects,scale)
        # El borde claro coincide con el apoyo real; las pilas ilustradas quedan debajo.
        row=level.tilemap.layers['solid'][14];col=0
        while col<level.tilemap.cols:
            if not row[col]:col+=1;continue
            left=col
            while col<level.tilemap.cols and row[col]:col+=1
            ground=pygame.Rect(left*16-ox,224-oy,(col-left)*16,48)
            clip=pygame.Rect(*(round(v*scale) for v in ground)).clip(surface.get_rect())
            previous=surface.get_clip();surface.set_clip(clip)
            surface.fill('#23364B',clip)
            for x in range(left*16,col*16,128):self._sprite(surface,0,pygame.Rect(x,224,128,48),(ox,oy),scale)
            surface.set_clip(previous)
            surface.fill('#53677E',(round(ground.left*scale),round(ground.top*scale),round(ground.w*scale),max(1,round(3*scale))))
            pygame.draw.line(surface,'#C5CBD0',(round(ground.left*scale),round(ground.top*scale)),(round(ground.right*scale),round(ground.top*scale)),max(1,round(scale)))
        for archive in level.archives:
            if not archive.restored:
                for y in range(0,224,32):self._sprite(surface,1,pygame.Rect(archive.gate_col*16,y,16,32),(ox,oy),scale)
            self._sprite(surface,5 if archive.restored else 4,archive.rect,(ox,oy),scale)
            self.draw_archive_state(surface,archive,level,(ox,oy),scale)
        platforms=level.tilemap.layers['platforms']
        for r,cells in enumerate(platforms):
            c=0
            while c<level.tilemap.cols:
                if not cells[c]:c+=1;continue
                start=c
                while c<level.tilemap.cols and cells[c]:c+=1
                self._sprite(surface,2,pygame.Rect(start*16,r*16,(c-start)*16,20),(ox,oy),scale)
        for exit in level.exits:self._sprite(surface,7 if level.exit_open else 6,exit.rect,(ox,oy),scale)
        layer=pygame.Surface((480,270),pygame.SRCALPHA)
        view=pygame.Rect(ox,oy,480,270)
        for lane,offset in level.purge_lanes:
            rect=lane.move(-ox,-oy);phase=level.purge_phase(offset)
            if not view.colliderect(lane):continue
            base=pygame.Rect(rect.x,rect.bottom-3,rect.w,6)
            layer.fill('#23364B',base);pygame.draw.rect(layer,'#8CA3BD',base,1)
            color='#DA716A' if phase=='active' else '#E9B77B' if phase=='warn' else '#87E7C7'
            for x in range(rect.left+1,rect.right-4,8):
                height=10 if phase=='active' else 3
                pygame.draw.polygon(layer,color,((x,rect.bottom),(x+3,rect.bottom-height),(x+6,rect.bottom)))
            if phase=='warn':
                pygame.draw.polygon(layer,color,((rect.centerx,rect.top-12),(rect.centerx-6,rect.top-2),(rect.centerx+6,rect.top-2)))
                pygame.draw.line(layer,'#23364B',(rect.centerx,rect.top-9),(rect.centerx,rect.top-6),1)
        for tile in level.tilemap.tiles_in('hazards',view):
            rect=tile.move(-ox,-oy);layer.fill('#6B364C',rect)
            for x in range(rect.left,rect.right,8):
                pygame.draw.polygon(layer,'#E9B77B',((x,rect.bottom),(x+4,rect.top),(x+7,rect.bottom)))
        for cp in level.checkpoints:
            post=pygame.Rect(cp.rect.centerx-2-ox,cp.rect.top+9-oy,4,7)
            layer.fill('#8CA3BD',post)
            pygame.draw.line(layer,'#D8C59C',(post.left-3,post.bottom-1),(post.right+3,post.bottom-1),2)
        for item in level.pickups:item.draw(layer,(ox,oy))
        for enemy in level.enemies:
            if isinstance(enemy,FileShard):enemy.draw(layer,(ox,oy))
        level.particles.draw(layer,(ox,oy),level.tilemap.solids_in(view))
        if level.game.debug['show_hitboxes']:level._draw_hitboxes(layer,(ox,oy))
        surface.blit(pygame.transform.scale(layer,size,self.overlay),(0,0))
        for cp in level.checkpoints:
            self._sprite(surface,9 if cp.active else 8,pygame.Rect(cp.rect.centerx-6,cp.rect.top-2,12,12),(ox,oy),scale)
            rect=cp.rect.move(-ox,-oy)
            dest=pygame.Rect(*(round(v*scale) for v in rect))
            if cp.rect.inflate(64,32).colliderect(level.player.rect):
                draw_exit_sign(surface,dest,self.assets,scale,'Reaparición activa' if cp.active else 'Punto de reaparición',cp.active)
            flash=level.checkpoint_flash
            if flash and flash[0]==cp.rect.centerx and not level.game.reduce_effects:
                p=(level.time-flash[1])/.7
                if 0<=p<1:pygame.draw.ellipse(surface,'#87E7C7',dest.inflate(round(p*10*scale),round(p*6*scale)),max(1,round(scale)))
        for exit in level.exits:
            if exit.rect.inflate(96,48).colliderect(level.player.rect):
                rect=exit.rect.move(-ox,-oy)
                title='Volver al escritorio' if level.exit_open else 'Recupera los tres archivos' if not level.word_done else 'El Archivo Corrupto bloquea la salida'
                draw_exit_sign(surface,pygame.Rect(*(round(v*scale) for v in rect)),self.assets,scale,title,level.exit_open)
        for boss in level.bosses:
            if view.inflate(100,100).colliderect(boss.rect):
                self.boss_art.draw(surface,boss,(ox,oy),scale,level.game.reduce_effects)
        if level.file_release:
            boss,remaining=level.file_release
            alpha=255 if level.game.reduce_effects and remaining>.4 else 0 if level.game.reduce_effects else round(255*remaining/.8)
            if alpha:self.boss_art.draw(surface,boss,(ox,oy),scale,level.game.reduce_effects,alpha)
        alpha=PraderaArt._player_alpha(level)
        if alpha:
            frame=character_frame(self.animations,level.player,level.game.reduce_effects,level.death_timer if level.dying else None)
            image,pivot,height=frame
            if alpha<255:image=image.copy();image.set_alpha(alpha)
            draw_character(surface,(image,pivot,height),((level.player.rect.centerx-ox)*scale,(level.player.rect.bottom-oy)*scale),18*scale,level.player.facing)
        if sword:=level.player.sword_rect():
            rect=sword.move(-ox,-oy)
            PraderaArt._draw_sword_arc(surface,pygame.Rect(*(round(v*scale) for v in rect)),level.player.facing,scale)
        level._post_fx(surface)
        self._ui(surface,level)

    def _ui(self,surface,level):
        ui=pygame.Surface((480,270),pygame.SRCALPHA)
        ui.fill('#16243C',(0,0,480,23));ui.fill('#344765',(0,23,480,15))
        ui.blit(self.font.render('Papelera / Archivos olvidados',False,'#F4EBD8'),(8,6))
        ui.blit(self.small.render('Restauración de archivos',False,'#C0CDE0'),(8,25))
        hud=pygame.Surface((145,29),pygame.SRCALPHA);hud.fill((22,36,60,230))
        p=level.player
        level.hud.draw(hud,p.hp,level.fragments_collected,level.fragments_total,p.stability.value if p.glitch else None,p.glitch.label if p.glitch else None)
        ui.blit(hud,(6,44))
        done=sum(a.restored for a in level.archives)
        boss=next((b for b in level.bosses if b.active),None)
        title=f'NUCLEO {boss.max_hp-boss.hp}/{boss.max_hp}' if boss else f'ARCHIVOS {done}/3'
        label=self.font.render(title,False,'#87E7C7' if level.word_done else '#FFE2A7')
        box=label.get_rect(topright=(470,47)).inflate(10,6);ui.fill('#16243C',box);ui.blit(label,label.get_rect(center=box.center))
        archive=level.near_archive()
        if boss:
            message='Clip [C/Y] + mantener W/Arriba: restaura el nucleo' if boss.state=='recover' else 'Sal de la carcasa para que se reconstruya' if boss.state=='stagger' else 'Otra descarga: sigue esquivando' if boss.state=='reload' else 'Esquiva los fragmentos. Espera la apertura'
            text=self.small.render(message,False,'#87E7C7' if boss.state=='recover' else '#FFE2A7')
            box=text.get_rect(center=(240,82)).inflate(12,10);ui.fill('#16243C',box);ui.blit(text,text.get_rect(center=box.center))
            if boss.state=='recover':
                ui.fill('#87E7C7',(box.left,box.bottom,round(box.w*boss.timer.remaining/boss.recovery_duration),3))
        elif archive:
            text=self.small.render(f'Restaurar: {archive.name}',False,'#F4EBD8')
            box=text.get_rect(center=(240,82)).inflate(16,10);ui.fill('#16243C',box);ui.blit(text,text.get_rect(center=box.center))
            width=round(box.w*min(1,level.restore_progress/level.RESTORE_TIME))
            ui.fill('#87E7C7',(box.left,box.bottom,width,3))
        elif level.word_done:
            label=self.small.render('Archivo restaurado. Vuelve por la puerta' if level.exit_open else 'Archivos a salvo. Sigue hasta el Archivo Corrupto',False,'#87E7C7')
            box=label.get_rect(center=(240,82)).inflate(12,8);ui.fill('#16243C',box);ui.blit(label,label.get_rect(center=box.center))
        if level.banner.active:
            label=self.font.render(level.banner_text,False,'#F4EBD8')
            box=label.get_rect(center=(240,112)).inflate(14,10);ui.fill('#344765',box);ui.blit(label,label.get_rect(center=box.center))
        ui.fill('#16243C',(0,255,480,15))
        nearby=any(abs(rect.centerx-p.rect.centerx)<80 for rect,_ in level.purge_lanes)
        footer='Purga: ambar avisa / rojo corta. Salta o espera' if nearby else 'Mantener W / Arriba: restaurar | Espacio/A: saltar'
        ui.blit(self.small.render(footer,False,'#C0CDE0'),(8,258))
        surface.blit(pygame.transform.scale(ui,surface.get_size(),self.overlay),(0,0))
