import pygame
from general.core.game import Game
from niveles._09_excel.escena import ExcelScene
from niveles._09_excel.arte.excel_art import ExcelArt


def test_selection_border_animates_without_revealing_or_changing_answers():
 game=Game()
 try:
  level=ExcelScene(game);art=ExcelArt(game.assets,'hombre');before=[c.value for c in level.gates[0].choices]
  def render(time,reduced):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_selection(image,pygame.Rect(50,60,200,30),time,reduced)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(.4,False)
  assert render(0,True)==render(.4,True)
  assert before==[c.value for c in level.gates[0].choices]
 finally:pygame.quit()


def test_excel_checkpoint_has_active_cell_style_and_correct_respawn():
 game=Game()
 try:
  level=ExcelScene(game);art=ExcelArt(game.assets,'hombre');cp=level.checkpoints[0]
  image=pygame.Surface((480,270),pygame.SRCALPHA);dest=pygame.Rect(100,130,32,32)
  art.draw_review_point(image,dest,cp,level,2);first=pygame.image.tobytes(image,'RGBA')
  level._activate(cp)
  image.fill((0,0,0,0));art.draw_review_point(image,dest,cp,level,2)
  assert first!=pygame.image.tobytes(image,'RGBA')
  assert tuple(level.player.spawn)==cp.respawn_point
 finally:pygame.quit()
