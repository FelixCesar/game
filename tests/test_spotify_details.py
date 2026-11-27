import pygame
from general.core.game import Game
from niveles._11_spotify.escena import SpotifyScene
from niveles._11_spotify.arte.spotify_art import SpotifyArt


def test_musical_ambience_moves_without_advancing_beat_and_reduced_is_static():
 game=Game()
 try:
  level=SpotifyScene(game);art=SpotifyArt(game.assets,'hombre');before=level.time
  def render(time,reduced):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_notes(image,(0,0),time,reduced,1)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(1,False)
  assert render(0,True)==render(1,True)
  assert level.time==before
 finally:pygame.quit()


def test_vinyl_checkpoint_tracks_activation_without_changing_music_or_hitbox():
 game=Game()
 try:
  level=SpotifyScene(game);art=SpotifyArt(game.assets,'hombre');cp=level.checkpoints[0];before=cp.rect.copy()
  image=pygame.Surface((480,270),pygame.SRCALPHA);dest=pygame.Rect(100,130,32,32)
  art.draw_checkpoint(image,dest,cp,level,2,False);first=pygame.image.tobytes(image,'RGBA')
  level._activate(cp)
  image.fill((0,0,0,0));art.draw_checkpoint(image,dest,cp,level,2,False)
  assert first!=pygame.image.tobytes(image,'RGBA')
  assert cp.rect==before and tuple(level.player.spawn)==cp.respawn_point
  assert level.time==0 and level.streak==0
 finally:pygame.quit()
