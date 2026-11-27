"""Excel: ascensores gráficos y referencias de dos celdas, usando las plataformas existentes."""
from niveles._09_excel import config as cfg
import pygame
from general.core import save
from types import SimpleNamespace
from general.entities.entity import Entity
from general.core.timer import Timer
from niveles._08_word.arte.word_platforms import MovingPage, WordTilemap, move_pages
from general.scenes.level_scene import LevelScene
from niveles._09_excel.jefes.ref_cell import RefCell
from niveles._08_word.enemigos.correction_mark import CorrectionMark
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp


class ExcelScene(LevelScene):
    BOSS_MUSIC = cfg.EXCEL_ESCENA_JEFE_MUSICA
    CHOICE_COOLDOWN = cfg.EXCEL_ESCENA_ELECCION_RECARGA
    def __init__(self,game,level_id='excel'):
        super().__init__(game,level_id)

    def _load(self):
        super()._load()
        self.word_art=None
        self.pages=[MovingPage(o) for o in self.tilemap.objects if o.type=='moving_page']
        self.tilemap=WordTilemap(self.tilemap,self.pages)
        self.choices=[]
        self.gates=[]
        self.solved_gates=getattr(self,'solved_gates',set())
        self.choice_timer=Timer(self.CHOICE_COOLDOWN)
        for obj in self.tilemap.objects:
            if obj.type=='word_choice':
                cell=Entity(*obj.rect);cell.index=int(obj.properties['index']);self.choices.append(cell)
            elif obj.type=='sheet_gate':
                row=int(obj.properties['gate_row'])
                if not 0<row<self.tilemap.rows:
                    raise ValueError('Fila de compuerta fuera de la hoja')
                total=int(obj.properties['a'])+int(obj.properties['b'])
                gate=SimpleNamespace(row=row,total=total,a=int(obj.properties['a']),b=int(obj.properties['b']),choices=[],solved=row in self.solved_gates)
                values=[total+1,total+2,total-1]
                values[(row//32)%3]=total
                for index,value in enumerate(values):
                    cell=Entity(obj.rect.left+index*112,obj.rect.top,64,18);cell.value=value;gate.choices.append(cell)
                self.gates.append(gate)
                if gate.solved:self._open_gate(gate)
        self.choices.sort(key=lambda c:c.index)
        if [c.index for c in self.choices]!=[0,1,2]:raise ValueError('Excel requiere A1, B1 y C1')

    def _open_gate(self,gate):
        gate.solved=True
        self.solved_gates.add(gate.row)
        for col in range(1,self.tilemap.cols-1):self.tilemap.layers['solid'][gate.row][col]=None

    def restart(self):
        self.solved_gates=set()
        super().restart()

    def _move_pages(self,dt):
        move_pages(self.pages,self.player,dt * cfg.MULTIPLICADOR_VELOCIDAD_PLATAFORMAS)

    def update(self,dt):
        if not self.game.input.pressed('pause') and not self.player.dead and self._arena(introductions_only=True):
            return
        if not self.game.input.pressed('pause'):
            self._move_pages(dt)
            self.choice_timer.update(dt)
        super().update(dt)

    def _arena(self,*,introductions_only=False):
        if self.player.rect.bottom>224:
            self.camera.bounds=pygame.Rect(0,0,self.tilemap.width,self.tilemap.height)
            return False
        lock=next((rect for rect in self.camera_locks if rect.contains(self.player.rect)),None)
        boss=next(iter(self.bosses),None)
        if lock and boss and not boss.active and boss.alive:
            self.camera.bounds=lock
            from niveles._09_excel.cinematicas.excel_boss_intro_scene import ExcelBossIntroScene
            if ExcelBossIntroScene.ENTRY_FLAG not in self.game.save['flags']:
                if not self.player.dead:
                    self.camera.update(self.player.rect,0,snap=True)
                    self.game.scenes.push(ExcelBossIntroScene(self.game,self,boss))
                    return True
            elif not introductions_only:
                boss.activate();self.game.audio.play_music(self.BOSS_MUSIC)
            return False
        return super()._arena(introductions_only=introductions_only)

    def _puzzles(self):
        if self.choice_timer.active:return
        for gate in self.gates:
            if gate.solved:continue
            for cell in gate.choices:
                if not self._sword_hits(cell):continue
                self.choice_timer.start()
                if cell.value==gate.total:
                    self._open_gate(gate)
                    self._show_banner('Formula valida. Fila desbloqueada')
                    self.game.audio.play_sfx('ui_confirm.wav')
                else:
                    self.enemies.append(CorrectionStamp(cell.rect.centerx-28,cell.rect.bottom-10,{'once':True}))
                    self._show_banner('Resultado incorrecto. Revisa la suma')
                    self.game.audio.play_sfx('ui_back.wav')
                return
        boss = next(iter(self.bosses),None)
        if not boss or not boss.active or not boss.alive or self.choice_timer.active:
            return
        for choice in self.choices:
            if not self._sword_hits(choice):
                continue
            self.choice_timer.start()
            result = boss.connect(choice.index)
            message = {'locked':'Esquiva. Espera la ventana verde de referencias.',
                       'linked':'Primera referencia fijada. Busca la segunda celda.',
                       'rejected':'La suma no coincide. Referencias reiniciadas.',
                       'solved':f'Formula reparada {boss.max_hp-boss.hp}/{boss.max_hp}'}[result]
            self._show_banner(message)
            if result in ('linked','solved'):
                self.game.audio.play_sfx('ui_confirm.wav')
            elif result == 'rejected':
                self.game.audio.play_sfx('ui_back.wav')
            break

    def _on_enemy_killed(self,enemy):
        LevelScene._on_enemy_killed(self,enemy)
        if isinstance(enemy,RefCell):
            enemy.spawned.clear()
            self.enemies = [e for e in self.enemies if not isinstance(e,(CorrectionMark,CorrectionStamp))]
            if 'excel_done' not in self.game.save['flags']:
                self.game.save['flags'].append('excel_done')
            # Continuar no obliga a repetir el jefe si se cierra durante el desenlace.
            self.game.save['level']='desktop'
            save.write(self.game.save)
            self._show_banner('Referencias restauradas. Salida al escritorio abierta')
            from niveles._09_excel.cinematicas.excel_ending_scene import ExcelEndingScene
            if not enemy.alive and not self.player.dead and self.game.scenes.top is self and ExcelEndingScene.SAVE_FLAG not in self.game.save['flags']:
                self.game.scenes.push(ExcelEndingScene(self.game,self,boss=enemy))
            else:
                self.game.audio.play_sfx('checkpoint.wav')

    def _go(self,target):
        from niveles._09_excel.cinematicas.excel_ending_scene import ExcelEndingScene
        if target=='desktop' and ExcelEndingScene.EXIT_FLAG not in self.game.save['flags']:
            if self.game.scenes.top is self:self.game.scenes.push(ExcelEndingScene(self.game,self,exiting=True))
            return
        LevelScene._go(self,target)

    def draw(self,surface):
        super().draw(surface)
        offset=self.camera.offset
        font=self.game.assets.font(None,12)
        for page in self.pages:surface.fill('#217346',page.rect.move(-offset[0],-offset[1]))
        for gate in self.gates:
            if gate.solved:continue
            for cell in gate.choices:
                rect=cell.rect.move(-offset[0],-offset[1]);surface.fill('#E2EFE7',rect)
                text=font.render(str(cell.value),False,'#174C31');surface.blit(text,text.get_rect(center=rect.center))
            text=font.render(f'{gate.a}+{gate.b}=?',False,'#174C31')
            surface.blit(text,(160,gate.choices[0].rect.top-offset[1]-16))
        boss=next(iter(self.bosses),None)
        if boss:
            for cell in self.choices:
                rect=cell.rect.move(-offset[0],-offset[1]);surface.fill('#E2EFE7',rect)
                text=font.render(boss.OPTIONS[boss.round][cell.index],False,'#174C31');surface.blit(text,text.get_rect(center=rect.center))

    def draw_presentation(self,surface):
        if self.word_art is None:
            from niveles._09_excel.arte.excel_art import ExcelArt
            try:
                self.word_art = ExcelArt(self.game.assets,self.game.save['character'])
            except (OSError,ValueError,pygame.error):
                self.word_art = False
        if self.word_art is False:return False
        self.word_art.draw(surface,self)
        self.last_frame=pygame.transform.scale(surface,(480,270))
        return True
