"""Autómata que encarna una nota de voz y permite interrumpirla con espada."""
from niveles._13_whatsapp import config as cfg
from general.entities.enemies.enemy import Enemy


class VoiceNote(Enemy):
    DAMAGE = cfg.VOZ_NOTA_DANO
    SIZE = cfg.VOZ_NOTA_TAMANO
    HP = cfg.VOZ_NOTA_VIDA

    def __init__(self,wave):
        super().__init__(wave.origin.x-self.SIZE[0]/2,wave.origin.y-self.SIZE[1],{})
        self.wave=wave
        self.facing=wave.direction
        self.damage=0

    def can_be_hit(self,player):
        return self.alive and not self.flash.active

    def take_hit(self,damage):
        if not self.can_be_hit(None):return
        super().take_hit(damage)
        self.wave.state='rest';self.wave.clock=0;self.wave.distance=0
