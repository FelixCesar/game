import pygame
from general.core.game import Game
from niveles._08_word.escena import WordScene
from niveles._08_word.arte.word_art import WordArt


def test_page_fold_animates_without_touching_collision_or_text():
 game=Game()
 try:
  level=WordScene(game);art=WordArt(game.assets,'hombre')
  page=level.pages[0];before=page.rect.copy();text=art.platform_text(level,page.origin.x)
  def render(time,reduced):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_page_fold(image,pygame.Rect(40,80,110,16),time,reduced)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(1,False)
  assert render(0,True)==render(1,True)
  assert page.rect==before and art.platform_text(level,page.origin.x)==text
 finally:pygame.quit()


def test_word_checkpoint_has_a_revised_state_and_keeps_respawn():
 game=Game()
 try:
  level=WordScene(game);art=WordArt(game.assets,'hombre');cp=level.checkpoints[0]
  image=pygame.Surface((480,270),pygame.SRCALPHA);dest=pygame.Rect(100,120,32,32)
  art.draw_review_point(image,dest,cp,level,2)
  first=pygame.image.tobytes(image,'RGBA')
  level._activate(cp)
  image.fill((0,0,0,0));art.draw_review_point(image,dest,cp,level,2)
  assert first!=pygame.image.tobytes(image,'RGBA')
  assert tuple(level.player.spawn)==cp.respawn_point
 finally:pygame.quit()
