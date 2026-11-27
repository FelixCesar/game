import pygame
from general.core.game import Game
from niveles._10_papelera.escena import RecycleScene
from niveles._10_papelera.arte.recycle_art import RecycleArt


def test_debris_animates_in_background_and_reduced_is_static():
 game=Game()
 try:
  art=RecycleArt(game.assets,'hombre')
  def render(time,reduced):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_debris(image,(0,0),time,reduced,1)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(1,False)
  assert render(0,True)==render(1,True)
 finally:pygame.quit()


def test_local_restore_progress_does_not_complete_archive_or_modify_timer():
 game=Game()
 try:
  level=RecycleScene(game);art=RecycleArt(game.assets,'hombre');archive=level.archives[0]
  offset=(archive.rect.x-100,archive.rect.y-100)
  frames=[]
  for progress in (0,.45,.85):
   level.restore_target=archive;level.restore_progress=progress
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_archive_state(image,archive,level,offset,1)
   frames.append(pygame.image.tobytes(image,'RGBA'))
   assert level.restore_progress==progress and not archive.restored
  assert len(set(frames))==3
 finally:pygame.quit()
