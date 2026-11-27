import pygame
from general.core.game import Game
from general.scenes.campaign_scene import CampaignScene
open_level=CampaignScene  # Arte anterior, no presentación de WhatsApp D04.
from niveles._13_whatsapp.arte.chat_details import ChatDetails


def test_message_progress_uses_read_timer_without_marking_message_complete():
 game=Game()
 try:
  game.save['flags']=['whatsapp_intro','whatsapp_entry_cinematic']
  level=open_level(game,'whatsapp');art=ChatDetails(game.assets)
  states=[]
  for progress in (0,.6,1.2):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   level.read_progress=progress
   art.draw_message(image,pygame.Rect(160,100,24,16),0,level,1)
   states.append(pygame.image.tobytes(image,'RGBA'))
   assert level.read_progress==progress and level.stage==0
  assert len(set(states))==3
 finally:pygame.quit()


def test_saved_chat_checkpoint_has_distinct_state_and_same_respawn():
 game=Game()
 try:
  level=open_level(game,'whatsapp');art=ChatDetails(game.assets);cp=level.checkpoints[0]
  image=pygame.Surface((480,270),pygame.SRCALPHA);dest=pygame.Rect(100,130,32,32)
  art.draw_checkpoint(image,dest,cp,level,2);first=pygame.image.tobytes(image,'RGBA')
  level._activate(cp)
  image.fill((0,0,0,0));art.draw_checkpoint(image,dest,cp,level,2)
  assert first!=pygame.image.tobytes(image,'RGBA')
  assert tuple(level.player.spawn)==cp.respawn_point
 finally:pygame.quit()


def test_offscreen_exit_does_not_leave_a_floating_label_at_screen_edge():
 from general.world.checkpoint_art import draw_exit_sign
 game=Game()
 try:
  image=pygame.Surface((480,270),pygame.SRCALPHA)
  draw_exit_sign(image,pygame.Rect(2500,150,32,48),game.assets,1,'Salida',False)
  assert not image.get_bounding_rect().w
 finally:pygame.quit()
