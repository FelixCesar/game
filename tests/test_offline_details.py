import pygame
from general.core.game import Game
from niveles._07_chrome.escena import OfflineScene
from niveles._07_chrome.arte.offline_art import OfflineArt


def test_chrome_breeze_is_visual_only_and_reduced_is_static():
 game=Game()
 try:
  level=OfflineScene(game);art=OfflineArt(game.assets,'hombre',level.tilemap)
  rect=level.player.rect.copy()
  def render(time,reduced):
   image=pygame.Surface((960,540),pygame.SRCALPHA)
   art.draw_breeze(image,pygame.Rect(0,0,480,270),time,reduced,2)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(1,False)
  assert render(0,True)==render(1,True)
  assert level.player.rect==rect
 finally:pygame.quit()


def test_browser_checkpoint_changes_only_on_activation():
 game=Game()
 try:
  level=OfflineScene(game);art=OfflineArt(game.assets,'hombre',level.tilemap)
  cp=level.checkpoints[0];before=cp.rect.copy()
  image=pygame.Surface((480,270),pygame.SRCALPHA)
  dest=pygame.Rect(100,130,32,32)
  art.draw_checkpoint(image,dest,cp,level,2)
  first=pygame.image.tobytes(image,'RGBA')
  level._activate(cp)
  image.fill((0,0,0,0));art.draw_checkpoint(image,dest,cp,level,2)
  assert first!=pygame.image.tobytes(image,'RGBA')
  assert cp.rect==before and tuple(level.player.spawn)==cp.respawn_point
 finally:pygame.quit()
