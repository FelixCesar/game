"""Ciudad de conversaciones: fuentes originales, arquitectura y criaturas D05."""
import pygame
from general.entities.character_art import CHARACTER_STATES, animation_frames, character_frame, draw_character
from niveles._13_whatsapp.mapas.chat_map import MESSAGES, REPLIES, BRIDGES
from niveles._01_pradera.arte.pradera_art import PraderaArt
from niveles._13_whatsapp.arte.chat_enemy_art import ChatEnemyArt
from niveles._13_whatsapp.enemigos.forwarder import Forwarder
from niveles._13_whatsapp.enemigos.voice_note import VoiceNote
from niveles._13_whatsapp.arte.group_art import GroupArt


class ChatArt:
    SOURCES=('art/whatsapp/fondo_v1.png','art/whatsapp/modulos_v1.png',*ChatEnemyArt.SOURCES,GroupArt.SOURCE)

    def __init__(self,assets,character):
        self.assets=assets
        self.animations={state:animation_frames(assets,character,state) for state in CHARACTER_STATES}
        self.background=assets.image(self.SOURCES[0])
        source=assets.image(self.SOURCES[1]);w,h=source.get_size()
        self.props=[]
        for i in range(6):
            x,y=round(i%3*w/3),round(i//3*h/2)
            cell=source.subsurface((x,y,round((i%3+1)*w/3)-x,round((i//3+1)*h/2)-y))
            bounds=cell.get_bounding_rect(min_alpha=190)
            if not bounds.w:raise ValueError('Módulo de WhatsApp vacío')
            self.props.append(cell.subsurface(bounds))
        # Tiras de la superficie de apoyo: se conservan las fuentes y su borde plano.
        self.props.extend((source.subsurface((20,232,460,72)),source.subsurface((530,218,460,72))))
        door=self.props[4]
        self.props.append(door.subsurface((0,door.get_height()//3,door.get_width()//12,door.get_height()//2)))
        self.enemies=ChatEnemyArt(assets)
        self.group_art=GroupArt(assets)
        self.scaled={};self.size=None;self.background_scaled=None

    def sprite(self,surface,index,dest):
        if not dest.colliderect(surface.get_rect()):return
        key=(index,dest.size)
        if key not in self.scaled:
            self.scaled[key]=pygame.transform.scale(self.props[index],dest.size)
        surface.blit(self.scaled[key],dest)

    def text(self,surface,text,pos,scale,color='#E5EAD8',size=10):
        image=self.assets.font(None,max(10,round(size*scale))).render(text,False,color)
        surface.blit(image,(round(pos[0]),round(pos[1])))

    def draw(self,surface,level):
        scale=surface.get_width()/480;ox,oy=level.camera.offset
        view=pygame.Rect(ox,oy,480,270)
        def project(rect):return pygame.Rect(*(round(v*scale) for v in rect.move(-ox,-oy)))
        if self.size!=surface.get_size():
            self.size=surface.get_size();self.scaled.clear()
            self.background_scaled=pygame.transform.scale(self.background,
                (round(level.tilemap.width*scale),round(level.tilemap.height*scale)))
            self.background_scaled.fill((170,190,195),special_flags=pygame.BLEND_RGB_MULT)
        surface.blit(self.background_scaled,(-round(ox*scale),-round(oy*scale)))
        # Los hilos revelan correspondencia, no indican el orden de cuatro terminales.
        for ident,(author,text,feet) in REPLIES.items():
            source=next(m for m in MESSAGES if m.ident==ident)
            a=project(source.rect).center;b=project(pygame.Rect(*feet,1,1)).center
            active=ident in level.conversation.verified
            pygame.draw.lines(surface,'#64D7AF' if active else '#36575B',False,
                              [a,(a[0],b[1]),b],max(1,round((2 if active else 1)*scale)))
        for layer in ('solid','platforms'):
            tiles=level.tilemap.tiles_in(layer,view)
            runs=[]
            for tile in tiles:
                if runs and runs[-1].top==tile.top and runs[-1].right==tile.left:runs[-1].w+=tile.w
                else:runs.append(tile.copy())
            for rect in runs:
                if layer=='solid' and rect.w==16:
                    self.sprite(surface,8,project(rect));continue
                for left in range(rect.left,rect.right,96):
                    chunk=pygame.Rect(left,rect.y,min(96,rect.right-left),20)
                    cited=any(y==chunk.y and chunk.colliderect(pygame.Rect(x-width//2,y,width,16))
                              for ident in level.conversation.verified for x,y,width in BRIDGES[ident])
                    self.sprite(surface,7 if cited else 6,project(chunk))
                    dest=project(chunk)
                    pygame.draw.line(surface,'#BEF0D6',dest.topleft,dest.topright,max(1,round(scale)))
        for message in MESSAGES:
            if not message.rect.inflate(180,80).colliderect(view):continue
            rect=pygame.Rect(0,0,132,52);rect.midbottom=(message.feet[0],message.feet[1]-3)
            dest=project(rect)
            verified=message.ident in level.conversation.verified
            self.sprite(surface,2,dest)
            self.text(surface,message.author,(dest.x+25*scale,dest.y+21*scale),scale,'#173D41',size=9)
            label='CITADO' if verified else 'Reenviado' if message.forwarded_from else message.stamp
            self.text(surface,label,(dest.x+25*scale,dest.y+33*scale),scale,'#36685E',8)
        for ident,(author,text,feet) in REPLIES.items():
            box=pygame.Rect(feet[0]-88,feet[1]-74,176,56)
            if not box.colliderect(view):continue
            dest=project(box);self.sprite(surface,2,dest)
            self.text(surface,author,(dest.x+30*scale,dest.y+23*scale),scale,'#36685E',7)
            self.text(surface,text,(dest.x+30*scale,dest.y+35*scale),scale,'#173D41',size=8)
        for wave in (*level.waves,*level.forward_waves.values()):
            origin=project(pygame.Rect(round(wave.origin.x),round(wave.origin.y)-16,16,16))
            if not origin.inflate(round(330*scale),50).colliderect(surface.get_rect()):continue
            if wave.state=='warn':
                width=round((12+18*wave.clock/wave.WARNING)*scale)
                pygame.draw.rect(surface,'#E3BA70',origin.inflate(width,0),max(1,round(scale)))
            elif wave.hitbox:
                dest=project(wave.hitbox)
                pygame.draw.arc(surface,'#FFE2A0',dest.inflate(8*scale,6*scale),-1.4,1.4,max(1,round(2*scale)))
        for cp in level.checkpoints:
            if cp.rect.colliderect(view):
                visual=pygame.Rect(0,0,18,28);visual.midbottom=cp.rect.midbottom
                dest=project(visual);self.sprite(surface,3,dest)
                if cp.active:
                    pygame.draw.line(surface,'#9BFFE2',dest.bottomleft,dest.bottomright,max(1,round(2*scale)))
        for enemy in level.enemies:
            if isinstance(enemy,(Forwarder,VoiceNote)) and enemy.rect.inflate(30,30).colliderect(view):
                self.enemies.draw(surface,enemy,(ox,oy),scale,level.game.reduce_effects)
        for kind,rect,remaining,facing in level.chat_defeats:
            if rect.inflate(30,30).colliderect(view):
                self.enemies.pose(surface,kind,7,((rect.centerx-ox)*scale,(rect.bottom-oy)*scale),
                    self.enemies.HEIGHTS[kind]*scale,facing,round(255*min(1,remaining/.4)))
        boss=level.group
        if boss and boss.alive and level.in_sanctuary:
            for ident,rect in boss.cards():
                message=next(m for m in MESSAGES if m.ident==ident)
                dest=project(rect.move(0,-14).inflate(30,14));self.sprite(surface,2,dest)
                self.text(surface,message.author,(dest.x+20*scale,dest.y+20*scale),scale,'#193E40',8)
                self.text(surface,message.stamp,(dest.x+20*scale,dest.y+31*scale),scale,'#36685E',8)
            self.group_art.draw(surface,boss,(ox,oy),scale)
            target=boss.target if boss.state=='warn' else boss.attack_rect()
            if target:
                dest=project(target)
                pygame.draw.rect(surface,'#E4B86D' if boss.state=='warn' else '#FFE4A0',dest,
                                 max(1,round((1 if boss.state=='warn' else 3)*scale)))
        layer=pygame.Surface((480,270),pygame.SRCALPHA)
        level.particles.draw(layer,(ox,oy))
        surface.blit(pygame.transform.scale(layer,surface.get_size()),(0,0))
        if level.player.rect.colliderect(view):
            alpha=PraderaArt._player_alpha(level)
            if alpha:
                frame=character_frame(self.animations,level.player,level.game.reduce_effects,level.death_timer)
                if alpha<255:
                    image,pivot,reference=frame;image=image.copy();image.set_alpha(alpha);frame=(image,pivot,reference)
                draw_character(surface,frame,((level.player.rect.centerx-ox)*scale,
                    (level.player.rect.bottom-oy)*scale),18*scale,level.player.facing)
        if sword:=level.player.sword_rect():
            PraderaArt._draw_sword_arc(surface,project(sword),level.player.facing,scale)
        exit_rect=project(level.exits[0].rect)
        if level.exits[0].rect.colliderect(view):
            self.sprite(surface,4 if level.word_done else 5,exit_rect)
            self.text(surface,'Escritorio',(exit_rect.x-6*scale,exit_rect.y-12*scale),scale,size=8)
        level._post_fx(surface)
        surface.fill('#0A1B22',(0,0,surface.get_width(),round(42*scale)))
        self.text(surface,'WHATSAPP / La conversación original',(9*scale,6*scale),scale,size=13)
        status=f'GRUPO {boss.hp}/3 · Vida {level.player.hp} · '+boss.REQUESTS[boss.phase-1] if boss and boss.alive else f'Fuentes {len(level.conversation.verified)}/3 · Ruido {level.conversation.noise}/3 · Vida {level.player.hp}'
        self.text(surface,status,(9*scale,25*scale),scale,size=9)
        nearby=level.nearest_message()
        surface.fill('#0A1B22',(0,surface.get_height()-round(42*scale),surface.get_width(),round(42*scale)))
        if boss and boss.alive:
            self.text(surface,'Cita ahora el original solicitado' if boss.state=='rest' else '¡Núcleo abierto! X / J: espada' if boss.state=='exposed' else 'Esquiva el aviso dorado. Las ondas bajas se pueden saltar.',(8*scale,232*scale),scale,size=10)
            label=level.banner_text if level.banner.active else 'W junto a una cita | Espacio: saltar | X / J: espada'
        elif nearby:
            self.text(surface,nearby.text,(8*scale,232*scale),scale,size=10)
            label='W: reenviar copia' if nearby.forwarded_from else 'W: citar este original'
        else:label=level.banner_text if level.banner.active else 'W: citar / guardar voz | Espacio: saltar las ondas | Esc: pausa'
        self.text(surface,label,(8*scale,249*scale),scale,'#9FD8C3',9)
