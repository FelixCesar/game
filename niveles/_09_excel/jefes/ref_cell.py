"""#¡REF!: reconstruye dos referencias distintas cuya suma resuelve la fórmula."""
from niveles._09_excel import config as cfg
from general.entities.bosses.boss_base import BossBase
from general.core.timer import Timer
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp


class RefCell(BossBase):
    DAMAGE = cfg.REFERENCIA_CELDA_DANO
    SIZE = cfg.REFERENCIA_CELDA_TAMANO
    INVULNERABLE = cfg.REFERENCIA_CELDA_INVULNERABLE
    IDLE = cfg.REFERENCIA_CELDA_REPOSO
    WARNING = cfg.REFERENCIA_CELDA_ADVERTENCIA
    CAST = cfg.REFERENCIA_CELDA_LANZAMIENTO
    STAGGER = cfg.REFERENCIA_CELDA_TAMBALEO
    NAME = cfg.REFERENCIA_CELDA_NOMBRE
    HP = cfg.REFERENCIA_CELDA_VIDA
    REVIEW = cfg.REFERENCIA_CELDA_REVISION
    VALUES = cfg.REFERENCIA_CELDA_VALORES
    TOTALS = cfg.REFERENCIA_CELDA_TOTALES
    OPTIONS = tuple(tuple(f'{name}={value}' for name,value in zip(('A1','B1','C1'),row)) for row in VALUES)

    def __init__(self,x,y,props,assets=None):
        super().__init__(x,y,props,assets)
        self.selected = set()
        self.state='idle'
        self.timer=Timer(self.IDLE);self.timer.start()

    @property
    def round(self):return min(len(self.VALUES)-1,self.max_hp-self.hp)

    @property
    def attack_columns(self):
        return (self.round%3,(self.round+1)%3) if self.hp>1 else (0,1,2)

    @property
    def can_answer(self):return self.active and self.alive and self.state=='review'

    def can_be_hit(self,player):return False

    def submit_typo(self):
        if not self.can_answer:return
        self.hp-=1;self.flash.start()
        self.alive=self.hp>0;self.state='stagger';self.timer.start(self.STAGGER)

    def reject_word(self):
        self.state='warn';self.timer.start(self.WARNING)

    def connect(self,index):
        if index not in (0,1,2):
            raise ValueError('Referencia fuera de A1, B1 y C1')
        if not self.can_answer:
            return 'locked'
        self.selected.add(index)
        if len(self.selected)<2:
            return 'linked'
        total = sum(self.VALUES[self.round][i] for i in self.selected)
        self.selected.clear()
        if total == self.TOTALS[self.round]:
            self.submit_typo()
            return 'solved'
        self.reject_word()
        return 'rejected'

    def update(self,dt,player,tilemap):
        super().update(dt,player,tilemap)
        if not self.active or not self.alive:return
        self.facing=-1 if player.rect.centerx<self.rect.centerx else 1
        self.timer.update(dt)
        if not self.timer.active:
            if self.state in ('idle','stagger','review'):
                self.state='warn';self.timer.start(self.WARNING)
            elif self.state=='warn':
                # Ataques por columnas anunciadas, en vez del abanico dirigido de Word.
                for index in self.attack_columns:
                    self.spawned.append(CorrectionStamp(64+index*112,214,{'once':True}))
                self.state='cast';self.timer.start(self.CAST)
            else:
                self.state='review';self.timer.start(self.REVIEW)
        if not self.can_answer:self.selected.clear()
