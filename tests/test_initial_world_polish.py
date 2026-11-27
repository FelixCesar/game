import pygame
import pytest
import settings as s
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from general.world.checkpoint_art import draw_checkpoint
from niveles._01_pradera.arte.pradera_art import PraderaArt


@pytest.mark.parametrize('name',['level1','level2'])
def test_initial_checkpoint_uses_shared_confirmation_and_retry_clears_it(name):
 game=Game()
 try:
  level=LevelScene(game,name)
  cp=level.checkpoints[0]
  level.time=2;level._activate(cp)
  assert level.checkpoint_flash==(cp.rect.centerx,2)
  assert cp.active and tuple(level.player.spawn)==cp.respawn_point
  assert level.draw_presentation(game.presentation)
  level.retry()
  assert level.checkpoint_flash is None
 finally:pygame.quit()


def test_wind_moves_only_canopy_and_never_the_source_or_foot_of_tree():
 source=pygame.Surface((30,90),pygame.SRCALPHA);source.fill('#62A35A')
 before=pygame.image.tobytes(source,'RGBA')
 def render(time,reduced):
  target=pygame.Surface((100,130),pygame.SRCALPHA)
  PraderaArt.draw_wind(target,source,pygame.Rect(30,20,30,90),time,0,reduced)
  return target
 first=render(0,False);second=render(1,False)
 assert pygame.image.tobytes(first,'RGBA')!=pygame.image.tobytes(second,'RGBA')
 assert pygame.image.tobytes(first.subsurface((0,90,100,30)),'RGBA')==pygame.image.tobytes(second.subsurface((0,90,100,30)),'RGBA')
 assert pygame.image.tobytes(render(0,True),'RGBA')==pygame.image.tobytes(render(1,True),'RGBA')
 assert pygame.image.tobytes(source,'RGBA')==before


@pytest.mark.parametrize('name',['level1','level2','missing','sandbox','notepad','offline','word','excel','recycle','spotify','explorer','whatsapp','youtube','root'])
def test_levels_confirm_checkpoints_or_restore_the_complete_final_duel(name):
 from general.scenes.levels import open_level
 game=Game()
 try:
  if name=='root':game.save['flags'].append('threshold_v1_betrayal')
  level=open_level(game,name)
  if name=='root':
   game.scenes.replace(level)
   assert not level.checkpoints and level.cursor.active
   level.player.hp=1;level.cursor.hp=3;level.retry()
   assert level.player.hp==s.VIDA_MAXIMA and level.cursor.hp==9
   assert level.cursor.active and game.scenes.top is level and not level.checkpoints
   return
  assert level.checkpoints
  level.time=2
  level._activate(level.checkpoints[0])
  assert level.checkpoint_flash==(level.checkpoints[0].rect.centerx,2)
  assert level.banner.active
  assert level.banner_text=='Punto de reaparición activado'
 finally:pygame.quit()
