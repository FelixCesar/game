"""Partitura por pulsos: usa la fase del nivel, nunca un segundo reloj de juego."""
import math
import pygame


class SpotifyMusic:
    TRACKS=('spotify_explore.wav','spotify_boss.wav')
    BEATS=32

    def __init__(self,audio,beat):
        self.audio=audio;self.beat=beat;self.key=None;self.raw={}
        self.rate,format,channels=pygame.mixer.get_init();self.stride=abs(format)//8*channels
        pygame.mixer.set_num_channels(max(9,pygame.mixer.get_num_channels()))
        pygame.mixer.set_reserved(1);self.channel=pygame.mixer.Channel(0)
        for name in self.TRACKS:
            sound=audio.assets.sound(f'music/{name}')
            if sound:self.raw[name]=sound.get_raw()

    def stop(self):
        if pygame.mixer.get_init():self.channel.stop()
        self.key=None

    def update(self,time,boss=False):
        if not self.audio.enabled:self.stop();return
        self.channel.set_volume(self.audio.music_volume)
        number=math.floor(time/self.beat);name=self.TRACKS[bool(boss)];key=(name,number)
        if self.key==key and self.channel.get_busy():return
        self.key=key
        if name not in self.raw:self.channel.stop();return
        local=number%self.BEATS;fraction=time/self.beat-number
        start=round((local+fraction)*self.beat*self.rate)*self.stride
        end=round((local+1)*self.beat*self.rate)*self.stride
        data=self.raw[name][start:end]
        if data:self.channel.play(pygame.mixer.Sound(buffer=data),fade_ms=4)
