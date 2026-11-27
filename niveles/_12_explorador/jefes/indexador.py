"""Un índice que persigue rutas: solo una referencia huérfana atasca sus cajones."""
from niveles._12_explorador import config as cfg
from general.entities.bosses.boss_base import BossBase


class Indexador(BossBase):
    DAMAGE = cfg.INDEXADOR_DANO
    NAME = cfg.INDEXADOR_NOMBRE
    HP = cfg.INDEXADOR_VIDA
    SIZE = cfg.INDEXADOR_TAMANO

    def __init__(self, x, y, props, assets=None):
        super().__init__(x, y, props, assets)
        self.state = 'idle'
        self.time = self.elapsed = 0.0
        self.target_x = self.rect.centerx
        self.orphan = False
        self.damage = 0

    @property
    def phase(self):
        # Tres fases por proporción de vida; sigue funcionando si se cambia HP en config.py.
        return max(1, min(3, 1 + (self.max_hp - self.hp) * 3 // max(1, self.max_hp)))

    def redirect(self, x, *, orphan):
        if not self.active or not self.alive or self.state != 'idle':
            return False
        self.target_x, self.orphan = x, orphan
        self.facing = 1 if x > self.rect.centerx else -1
        self.state, self.time = 'warn', 0.0
        return True

    def can_be_hit(self, player):
        return self.alive and self.state == 'exposed' and not self.flash.active

    def take_hit(self, damage):
        if not self.can_be_hit(None):
            return
        super().take_hit(damage)
        self.state, self.time = ('recover' if self.alive else 'dead'), 0.0

    def update(self, dt, player, tilemap):
        if not self.active or not self.alive:
            return
        self.flash.update(dt)
        self.time += dt
        self.elapsed += dt
        self.damage = 0
        if self.state == 'idle' and self.time >= cfg.INDEXADOR_REPOSO_TIEMPO and player is not None:
            self.redirect(player.rect.centerx, orphan=False)
        if self.state == 'warn' and self.time >= cfg.INDEXADOR_ADVERTENCIA_TIEMPO:
            self.state, self.time = 'charge', 0.0
        elif self.state == 'charge':
            dx = self.target_x - self.rect.centerx
            step = min(abs(dx), (cfg.INDEXADOR_EMBESTIDA_VELOCIDAD + cfg.INDEXADOR_FASE_VELOCIDAD * self.phase) * dt)
            self.pos.x += step * (1 if dx > 0 else -1)
            self.rect.x = round(self.pos.x)
            self.damage = cfg.INDEXADOR_DANO
            if abs(self.rect.centerx - self.target_x) <= 2:
                self.state = 'exposed' if self.orphan else 'recover'
                self.time = 0.0
                self.damage = 0
        elif self.state in ('recover', 'exposed'):
            if self.time >= (cfg.INDEXADOR_VULNERABLE_TIEMPO if self.state == 'exposed' else cfg.INDEXADOR_RECUPERACION_TIEMPO):
                self.state, self.time = 'idle', 0.0

    def attack_rect(self):
        return self.rect.inflate(20, -8) if self.state == 'charge' and self.active else None
