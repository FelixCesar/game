"""Ascenso por conversaciones: citar fuentes crea puentes; las copias producen ruido."""
from niveles._13_whatsapp import config as cfg
import pygame
from general.core import save
from general.scenes.level_scene import LevelScene
from niveles._13_whatsapp.mapas.chat_map import Conversation, MESSAGES, BRIDGES, DETOURS, add_platforms, chat_map
from niveles._13_whatsapp.arte.voice_wave import VoiceWave
from niveles._13_whatsapp.enemigos.forwarder import Forwarder
from niveles._13_whatsapp.enemigos.voice_note import VoiceNote
from niveles._13_whatsapp.jefes.conversation_group import ConversationGroup


class WhatsAppScene(LevelScene):
    VOICE_FLAG='chat_v2_voice'
    ROUTE_FLAG='chat_v2_route_done'
    INTERACT_REACH = cfg.WHATSAPP_APLICACION_ESCENA_INTERACCION_ALCANCE
    HEARING_RANGE = cfg.WHATSAPP_APLICACION_ESCENA_AUDICION_RANGO
    DISCOVERY_FLAG='chat_v3_discovery'
    BOSS_FLAG='chat_v3_group_done'
    ARENA=pygame.Rect(0,64,640,320)

    def __init__(self,game,level_id='whatsapp'):
        super().__init__(game,level_id)

    def _create_tilemap(self):
        return chat_map()

    def _load(self):
        super()._load()
        self.conversation=Conversation(self.game.save['flags'])
        for ident in self.conversation.verified:
            add_platforms(self.tilemap,BRIDGES[ident])
        self.word_done=self.BOSS_FLAG in self.game.save['flags'] and self.conversation.complete
        self.group=None;self.in_sanctuary=False
        self.waves=[VoiceWave((496,992),-1),VoiceWave((512,704),-1),VoiceWave((544,576),-1)]
        self.enemies.extend(VoiceNote(wave) for wave in self.waves)
        for source,x,y,left,right in (('name',448,906,384,464),('voice',552,554,512,568)):
            if source not in self.conversation.verified:
                self.enemies.append(Forwarder(x,y,{'source':source,'patrol_min':left,'patrol_max':right}))
        self.chat_defeats=[]
        self.forward_waves={}
        self.chat_art=None
        if self.DISCOVERY_FLAG in self.game.save['flags'] or self.BOSS_FLAG in self.game.save['flags']:
            self._start_group()

    def _movie(self,mode):
        from niveles._13_whatsapp.cinematicas.chat_cinematic_scene import ChatCinematicScene
        self.game.scenes.push(ChatCinematicScene(self.game,self,mode))

    def _begin_group_movie(self):
        if 'chat_v3_movie_boss' not in self.game.save['flags']:self._movie('boss')
        else:self._start_group()

    def _play_level_music(self):
        group=getattr(self,'group',None)
        if group and group.alive and getattr(self,'in_sanctuary',False):
            self.game.audio.play_music(self.BOSS_MUSIC)
        else:super()._play_level_music()

    def _start_group(self):
        if not self.in_sanctuary:
            add_platforms(self.tilemap,((320,288,576),))
            self.in_sanctuary=True
            self.player.rect.midbottom=(112,288);self.player.pos.update(self.player.rect.topleft)
            self.player.vel.update(0,0)
            self.checkpoint=tuple(self.player.pos);self.player.spawn.update(self.checkpoint)
            self.exits[0].rect.update(48,240,32,48)
            self.camera.bounds=self.ARENA.copy();self.camera.update(self.player.rect,0,snap=True)
        if self.BOSS_FLAG not in self.game.save['flags'] and self.group is None:
            self.group=ConversationGroup();self.group.activate()
            self.enemies.append(self.group);self.bosses.append(self.group)
            self._play_level_music()
            self._show_banner('Esquiva el ataque. Durante el silencio, cita el original solicitado')

    def on_enter(self):
        self.game.save['level']='whatsapp'
        save.write(self.game.save)
        self._show_banner('W: citar. Sigue las respuestas hasta la voz original')
        if self.BOSS_FLAG in self.game.save['flags'] and 'chat_v3_movie_defeat' not in self.game.save['flags']:
            self._movie('defeat')
        elif self.DISCOVERY_FLAG in self.game.save['flags'] and 'chat_v3_movie_boss' not in self.game.save['flags']:
            self._movie('boss')
        elif 'chat_v3_movie_entry' not in self.game.save['flags']:self._movie('entry')

    def nearest_message(self):
        return next((m for m in MESSAGES
                     if m.rect.inflate(*self.INTERACT_REACH).colliderect(self.player.rect)),None)

    def _puzzles(self):
        if self.player.dead or not self.player.on_ground or not self.game.input.pressed('interact'):
            return
        if self.in_sanctuary and self.group and self.group.alive:
            card=next((ident for ident,rect in self.group.cards() if rect.inflate(20,16).colliderect(self.player.rect)),None)
            if card is not None:
                state=self.group.state
                correct=self.group.quote(card)
                self.game.audio.play_sfx('ui_confirm.wav' if correct else 'ui_back.wav')
                self._show_banner('Cita completa: ¡golpea el núcleo!' if correct else
                                  'Era un reenvío. El grupo vuelve a gritar' if state=='rest' else
                                  'Espera a que terminen de hablar; cita durante el silencio')
            return
        message=self.nearest_message()
        if message:
            result=self.conversation.quote(message.ident)
            if result in ('verified','already'):
                for enemy in self.enemies:
                    if isinstance(enemy,Forwarder) and enemy.source==message.ident:enemy.quiet()
            if result=='verified':
                add_platforms(self.tilemap,BRIDGES[message.ident])
                flag=Conversation.PREFIX+message.ident
                if flag not in self.game.save['flags']:self.game.save['flags'].append(flag)
                self.forward_waves.clear()
                save.write(self.game.save)
                self.game.audio.play_sfx('checkpoint.wav')
                self._show_banner('Fuente citada: el puente conecta con su respuesta')
            elif result=='forwarded':
                add_platforms(self.tilemap,DETOURS[message.ident])
                if message.ident not in self.forward_waves:
                    self.forward_waves[message.ident]=VoiceWave(message.feet,-1)
                self.game.audio.play_sfx('ui_back.wav')
                self._show_banner('Es una copia. Desvío ruidoso: vuelve a la fuente indicada')
            else:
                self.forward_waves.clear()
                self._show_banner('Fuente reconfirmada: ruido eliminado')
            return
        final=pygame.Rect(112,352,48,32)
        if final.inflate(30,12).colliderect(self.player.rect):
            if not self.conversation.complete:
                self._show_banner('La nota está fragmentada. Reconecta las tres fuentes originales')
                return
            if self.BOSS_FLAG not in self.game.save['flags']:self._movie('discovery')

    def _combat(self,dt):
        super()._combat(dt)
        if self.player.dead:return
        for wave in (*self.waves,*self.forward_waves.values()):
            if abs(self.player.rect.bottom-wave.origin.y)>self.HEARING_RANGE:continue
            previous=wave.state
            wave.update(dt)
            if previous=='warn' and wave.state=='wave':
                self.game.audio.play_sfx('intro_scrape.wav')
            if wave.hitbox and wave.hitbox.colliderect(self.player.rect):
                self._hurt(cfg.WHATSAPP_APLICACION_ESCENA_PELIGRO_DANO,wave.origin.x)

    def update(self,dt):
        if self.game.scenes.top is not self:return
        super().update(dt)
        if self.game.scenes.top is self:
            self.chat_defeats=[(kind,rect,time-dt,facing) for kind,rect,time,facing in self.chat_defeats if time>dt]

    def _on_enemy_killed(self,enemy):
        if isinstance(enemy,ConversationGroup):
            if enemy in self.bosses:self.bosses.remove(enemy)
            if self.BOSS_FLAG not in self.game.save['flags']:self.game.save['flags'].append(self.BOSS_FLAG)
            save.write(self.game.save)
            self._movie('defeat')
            return
        if isinstance(enemy,(Forwarder,VoiceNote)):
            kind=0 if isinstance(enemy,Forwarder) else 1
            if kind==1 and enemy.wave in self.waves:self.waves.remove(enemy.wave)
            self.chat_defeats.append((kind,enemy.rect.copy(),.65,enemy.facing))
            self.particles.emit(enemy.rect.center,1 if self.game.reduce_effects else 5,
                                ('#F2E8CE','#6BAC8C','#C99E56'),speed=25,life=.3)
            self.game.audio.play_sfx('shatter.wav')
            return
        super()._on_enemy_killed(enemy)

    def _go(self,target):
        if not self.word_done:return
        if 'chat_v3_movie_exit' not in self.game.save['flags']:
            self._movie('exit')
            return
        if self.ROUTE_FLAG not in self.game.save['flags']:
            self.game.save['flags'].append(self.ROUTE_FLAG)
        if 'whatsapp_done' not in self.game.save['flags']:self.game.save['flags'].append('whatsapp_done')
        save.write(self.game.save)
        super()._go(target)

    def _arena(self,*,introductions_only=False):
        self.camera.bounds=self.ARENA.copy() if self.in_sanctuary else pygame.Rect(0,0,self.tilemap.width,self.tilemap.height)
        return False

    def draw_presentation(self,surface):
        if self.chat_art is None:
            from niveles._13_whatsapp.arte.chat_art import ChatArt
            self.chat_art=ChatArt(self.game.assets,self.game.save['character'])
        self.chat_art.draw(surface,self)
        self.last_frame=pygame.transform.scale(surface,(480,270))
        return True
