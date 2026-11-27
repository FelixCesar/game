import pygame
from general.core.game import Game
from general.scenes.level_scene import LevelScene
from niveles._06_bloc.arte.notepad_art import NotepadArt


def test_document_caret_animates_without_changing_poem_and_reduced_is_static():
 game=Game()
 try:
  art=NotepadArt(game.assets,'hombre');poem=art.POEM
  def render(time,reduced):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_document(image,(0,1800),time,reduced)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(.8,False)
  assert render(0,True)==render(.8,True)
  assert art.POEM==poem
 finally:pygame.quit()


def test_notepad_savepoint_reflects_activation_without_changing_collision():
 game=Game()
 try:
  level=LevelScene(game,'notepad');art=NotepadArt(game.assets,'hombre')
  cp=level.checkpoints[0];before=cp.rect.copy()
  surface=pygame.Surface((480,270),pygame.SRCALPHA)
  dest=pygame.Rect(150,150,32,32)
  art.draw_savepoint(surface,dest,cp,level,2)
  inactive=pygame.image.tobytes(surface,'RGBA')
  level._activate(cp)
  surface.fill((0,0,0,0));art.draw_savepoint(surface,dest,cp,level,2)
  assert inactive!=pygame.image.tobytes(surface,'RGBA')
  assert cp.rect==before and tuple(level.player.spawn)==cp.respawn_point
 finally:pygame.quit()
