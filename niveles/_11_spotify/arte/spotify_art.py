"""Catedral musical original y superficies de ecualizador con colisión visible."""
import math
import pygame
from general.entities.character_art import CHARACTER_STATES,animation_frames,character_frame,draw_character
from niveles._11_spotify.arte.dj_shuffle_art import DJShuffleArt
from general.world.checkpoint_art import draw_exit_sign


def draw_devices(surface,level,scale,art=None):
    ox,oy=level.camera.offset
    def box(rect):return pygame.Rect(*(round(v*scale) for v in rect.move(-ox,-oy)))
    for rect in level.equalizers:
        color={'safe':'#4F786F','warn':'#E6BA6A','active':'#EB7978'}[level.equalizer_phase]
        dest=box(rect);pygame.draw.rect(surface,'#101E30',dest)
        for x in range(rect.x,rect.right,8):
            column=box(pygame.Rect(x,rect.y if level.equalizer_phase=='active' else rect.bottom-3,5,rect.h if level.equalizer_phase=='active' else 3))
            surface.fill(color,column)
        if level.equalizer_phase=='warn':
            p=box(pygame.Rect(rect.centerx-4,rect.top-12,8,8))
            pygame.draw.polygon(surface,color,(p.midtop,p.bottomleft,p.bottomright))
    for key,rect,gate,done in level.consoles:
        dest=box(rect)
        if art:art.sprite(surface,1,pygame.Rect(rect.centerx-27,rect.bottom-40,54,40),(ox,oy),scale)
        else:
            surface.fill('#172E38',dest);pygame.draw.rect(surface,'#B69A62',dest,max(1,round(scale)))
        center=box(pygame.Rect(rect.centerx-9,rect.y+6,18,18)).center
        color='#87E7C7' if done or level.on_beat else '#E6BA6A'
        pygame.draw.circle(surface,color,center,max(1,round(8*scale)),max(1,round(2*scale)))
        pygame.draw.polygon(surface,color,((center[0]-2*scale,center[1]-3*scale),(center[0]+3*scale,center[1]),(center[0]-2*scale,center[1]+3*scale)))
        for i in range(key+3):
            lit=done or (level.active_console==key and i<level.streak)
            surface.fill('#87E7C7' if lit else '#3C5762',box(pygame.Rect(rect.x+3+i*5,rect.bottom-5,3,2)))
        if not done:
            barrier=box(pygame.Rect(gate*16,38,16,186))
            if art:art.sprite(surface,2,pygame.Rect(gate*16-10,38,36,186),(ox,oy),scale)
            else:
                surface.fill('#182A3A',barrier);pygame.draw.rect(surface,'#588C79',barrier,max(1,round(scale)))
    for exit in level.exits:
        dest=box(exit.rect);surface.fill('#102332',dest)
        if art:art.sprite(surface,3,pygame.Rect(exit.rect.centerx-40,exit.rect.y,80,64),(ox,oy),scale)
        else:pygame.draw.rect(surface,'#87E7C7' if level.word_done else '#B69A62',dest,max(1,round(2*scale)))
        pygame.draw.circle(surface,'#87E7C7',dest.center,max(1,round(9*scale)),max(1,round(2*scale)))
        if level.exit_open:pygame.draw.polygon(surface,'#87E7C7',((dest.centerx-3*scale,dest.centery-5*scale),(dest.centerx+5*scale,dest.centery),(dest.centerx-3*scale,dest.centery+5*scale)))


def draw_dj_cues(surface,level,scale,art=None):
    ox,oy=level.camera.offset
    for boss in level.bosses:
        if not level.word_done:continue
        color='#EB7978' if boss.state=='attack' else '#E6BA6A'
        if boss.active and boss.state in ('warn','attack'):
            for zone in boss.zones():
                rect=pygame.Rect(*(round(v*scale) for v in zone.move(-ox,-oy)))
                height=12 if boss.state=='attack' else 3
                for x in range(rect.left,rect.right,max(1,round(8*scale))):surface.fill(color,(x,rect.bottom-height*scale,5*scale,height*scale))
        if art:art.sprite(surface,1,pygame.Rect(boss.pad.centerx-27,184,54,40),(ox,oy),scale)
        else:pygame.draw.rect(surface,'#B69A62',boss.pad.move(-ox,-oy),2)
        color='#87E7C7' if boss.pause_open else '#E6BA6A'
        for x in (boss.pad.centerx-4,boss.pad.centerx+1):surface.fill(color,((x-ox)*scale,(196-oy)*scale,3*scale,9*scale))


class SpotifyArt:
    SOURCES=('art/spotify/fondo_v1.png','art/spotify/escenario_fuente_v1.png',*DJShuffleArt.SOURCES)

    def __init__(self,assets,character):
        self.assets=assets
        self.background=assets.image(self.SOURCES[0]);self.backgrounds={}
        self.dj=DJShuffleArt(assets)
        source=assets.image(self.SOURCES[1]);self.frames=[];self.cache={}
        if source.get_size()!=(1536,1024) or not source.get_masks()[3]:raise ValueError('Atlas musical incompatible')
        for rect in ((0,0,768,440),(768,0,768,440),(0,440,768,584),(768,440,768,584)):
            cell=source.subsurface(rect);bounds=cell.get_bounding_rect(min_alpha=200)
            if not bounds.w:raise ValueError('Objeto musical vacío')
            self.frames.append(cell.subsurface(bounds))
        self.animations={s:animation_frames(assets,character,s) for s in CHARACTER_STATES}
        self.font=assets.font(None,12)
        self.overlay=None

    @staticmethod
    def draw_notes(surface,offset,time,reduced,scale):
        """Notas apagadas en el fondo, sin pulsos que compitan con el compás jugable."""
        if reduced:return
        for i in range(4):
            x=(i*139+math.sin(time*.5+i)*5-offset[0]*.12)%540-30
            y=166-(time*5+i*23)%80-offset[1]*.1
            color='#56677A'
            note=pygame.Rect(round(x*scale),round(y*scale),max(1,round(4*scale)),max(1,round(2*scale)))
            pygame.draw.ellipse(surface,color,note)
            stem=(note.right-1,note.top-round(7*scale))
            pygame.draw.line(surface,color,(note.right-1,note.centery),stem,max(1,round(scale)))
            pygame.draw.line(surface,color,stem,(stem[0]+3*scale,stem[1]+2*scale),max(1,round(scale)))

    def draw_checkpoint(self,surface,dest,checkpoint,level,scale,labels=True):
        x,y=dest.centerx,dest.bottom
        stroke=max(1,round(scale))
        center=(round(x),round(y-10*scale))
        color='#87E7C7' if checkpoint.active else '#B69A62'
        pygame.draw.rect(surface,'#172E38',(round(x-8*scale),round(y-3*scale),round(16*scale),round(3*scale)))
        pygame.draw.circle(surface,'#0D1828',center,max(1,round(9*scale)))
        for radius in (5,7,9):pygame.draw.circle(surface,'#526B75',center,max(1,round(radius*scale)),stroke)
        pygame.draw.circle(surface,color,center,max(1,round(3*scale)))
        pygame.draw.circle(surface,'#172E38',center,max(1,round(scale)))
        if checkpoint.active:
            pygame.draw.lines(surface,color,False,[(x+3*scale,y-6*scale),(x+5*scale,y-4*scale),(x+9*scale,y-9*scale)],stroke)
        flash=level.checkpoint_flash
        if flash and flash[0]==checkpoint.rect.centerx and not level.game.reduce_effects:
            p=(level.time-flash[1])/.7
            if 0<=p<1:pygame.draw.circle(surface,color,center,max(1,round((10+p*7)*scale)),stroke)
        if labels and checkpoint.rect.inflate(64,32).colliderect(level.player.rect):
            draw_exit_sign(surface,dest,self.assets,scale,'Reaparición activa' if checkpoint.active else 'Punto de reaparición',checkpoint.active)

    def sprite(self,surface,index,rect,offset,scale):
        dest=pygame.Rect(*(round(v*scale) for v in rect.move(-offset[0],-offset[1])))
        if not surface.get_rect().colliderect(dest):return
        key=(index,dest.size)
        if key not in self.cache:self.cache[key]=pygame.transform.scale(self.frames[index],dest.size)
        surface.blit(self.cache[key],dest)

    def draw(self,surface,level,*,show_ui=True):
        size=surface.get_size();scale=size[0]/480;ox,oy=level.camera.offset
        if self.overlay is None or self.overlay.get_size()!=size:
            self.overlay=pygame.Surface(size,pygame.SRCALPHA)
        if size not in self.backgrounds:
            self.backgrounds.clear();self.backgrounds[size]=pygame.transform.scale(self.background,size)
        shift=round(ox*.06*scale)%size[0]
        surface.blit(self.backgrounds[size],(-shift,0));surface.blit(self.backgrounds[size],(size[0]-shift,0))
        self.draw_notes(surface,(ox,oy),level.time,level.game.reduce_effects,scale)
        layer=pygame.Surface((480,270),pygame.SRCALPHA);view=pygame.Rect(ox,oy,480,270)
        for name in ('solid','platforms'):
            for row,cells in enumerate(level.tilemap.layers[name]):
                if name=='solid' and row!=14:continue
                col=0
                while col<len(cells):
                    if not cells[col]:col+=1;continue
                    start=col
                    while col<len(cells) and cells[col]:col+=1
                    height=54 if name=='solid' else 28;top=row*16-round(height*.36)
                    clip=pygame.Rect(round((start*16-ox)*scale),round((top-oy)*scale),round((col-start)*16*scale),round(height*scale))
                    previous=surface.get_clip();surface.set_clip(previous.clip(clip))
                    for x in range(start*16,col*16,128):self.sprite(surface,0,pygame.Rect(x,top,128,height),(ox,oy),scale)
                    surface.set_clip(previous)
        for tile in level.tilemap.tiles_in('hazards',view):
            rect=tile.move(-ox,-oy)
            for x in range(rect.x,rect.right,8):pygame.draw.polygon(layer,'#EB7978',((x,rect.bottom),(x+4,rect.top),(x+7,rect.bottom)))
        for item in level.pickups:item.draw(layer,(ox,oy))
        level.particles.draw(layer,(ox,oy));surface.blit(pygame.transform.scale(layer,size,self.overlay),(0,0))
        for page in level.pages:
            x=round((page.rect.left-5-ox)*scale)
            top=round((page.origin.y+page.distance-oy)*scale);bottom=round((page.origin.y-oy)*scale)
            pygame.draw.line(surface,'#B69A62',(x,top),(x,bottom),max(1,round(scale)))
            for y in (top,bottom):pygame.draw.line(surface,'#87E7C7',(x-2*scale,y),(x+2*scale,y),max(1,round(scale)))
            self.sprite(surface,0,pygame.Rect(page.rect.x,page.rect.y-10,page.rect.w,28),(ox,oy),scale)
        draw_devices(surface,level,scale,self)
        draw_dj_cues(surface,level,scale,self)
        for cp in level.checkpoints:
            if cp.rect.inflate(70,40).colliderect(view):
                rect=cp.rect.move(-ox,-oy)
                self.draw_checkpoint(surface,pygame.Rect(*(round(v*scale) for v in rect)),cp,level,scale,show_ui)
        if show_ui:
            for exit in level.exits:
                if exit.rect.inflate(96,48).colliderect(level.player.rect):
                    rect=exit.rect.move(-ox,-oy)
                    title='Volver al escritorio' if level.exit_open else 'Completa las tres pistas' if not level.word_done else 'DJ Shuffle bloquea la salida'
                    draw_exit_sign(surface,pygame.Rect(*(round(v*scale) for v in rect)),self.assets,scale,title,level.exit_open)
        boss=next(iter(level.bosses),None)
        if boss:
            if view.inflate(100,100).colliderect(boss.rect):self.dj.draw(surface,boss,(ox,oy),scale)
        if level.dj_release:
            defeated,remaining=level.dj_release
            if remaining>.4:self.dj.draw(surface,defeated,(ox,oy),scale)
        if not level.player.dead:
            frame=character_frame(self.animations,level.player,level.game.reduce_effects)
            draw_character(surface,frame,((level.player.rect.centerx-ox)*scale,(level.player.rect.bottom-oy)*scale),18*scale,level.player.facing)
        if not show_ui:return
        ui=pygame.Surface((480,270),pygame.SRCALPHA);ui.fill('#101F30',(0,0,480,38));ui.fill('#101F30',(0,250,480,20))
        done=sum(c[3] for c in level.consoles)
        ui.blit(self.font.render(f'Spotify / Catedral del pulso    Pistas {done}/3',False,'#BDEAD3'),(8,7))
        shown_beat=round(level.time/level.BEAT) if level.on_beat else level.beat_number
        message=f'Pulso {shown_beat%4+1}/4  |  '+('AHORA' if level.on_beat else 'Espera el aro verde')
        ui.blit(self.font.render(message,False,'#87E7C7' if level.on_beat else '#E6BA6A'),(8,23))
        for i in range(4):pygame.draw.circle(ui,'#87E7C7' if i==shown_beat%4 and level.on_beat else '#4F786F',(424+i*14,24),4,0 if i==shown_beat%4 and level.on_beat else 1)
        hud=pygame.Surface((145,29),pygame.SRCALPHA);hud.fill((16,31,48,235))
        level.hud.draw(hud,level.player.hp,level.fragments_collected,level.fragments_total,level.player.stability.value if level.player.glitch else None,level.player.glitch.label if level.player.glitch else None)
        ui.blit(hud,(6,44))
        console=level.near_console()
        hint=f'W/Arriba al compas: {level.streak}/{console[0]+3} pulsos seguidos' if console else 'Ecualizador: ambar avisa, rojo corta. Salta o espera'
        if not console and any(p.rect.inflate(96,80).colliderect(level.player.rect) for p in level.pages):hint='Puente musical: espera abajo, salta y viaja'
        if boss and boss.active:
            hint='PAUSA AHORA: W/Arriba en la mesa' if boss.pause_open else 'Esquiva la zona marcada. Pausa en el cuarto pulso'
            if boss.state=='open' and not boss.pause_open:hint='Ventana cerrada. Espera el siguiente compas'
            label=self.font.render(f'DJ Shuffle  {boss.hp}/{boss.max_hp}',False,'#87E7C7')
            ui.fill('#101F30',label.get_rect(topleft=(330,48)).inflate(8,6))
            ui.blit(label,(330,48))
        elif level.word_done:hint='DJ Shuffle espera a la derecha' if boss else 'DJ silenciado. La salida esta abierta'
        ui.blit(self.font.render(hint,False,'#BDEAD3'),(8,255))
        if level.banner.active:
            label=self.font.render(level.banner_text,False,'#FFF1CC');rect=label.get_rect(center=(240,88)).inflate(12,8)
            ui.fill('#172E38',rect);ui.blit(label,label.get_rect(center=rect.center))
        surface.blit(pygame.transform.scale(ui,size,self.overlay),(0,0))
