import pygame
from general.core.game import Game
from general.world.campaign_art import CampaignArt
from general.scenes.levels import open_level


def test_folder_opening_has_motion_and_reduced_keeps_it_static():
 game=Game()
 try:
  art=CampaignArt(game.assets,'hombre')
  def render(time,reduced):
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_folder(image,pygame.Rect(100,100,80,48),'Documentos',False,True,time,reduced,2)
   return pygame.image.tobytes(image,'RGBA')
  assert render(0,False)!=render(1,False)
  assert render(0,True)==render(1,True)
 finally:pygame.quit()


def test_explorer_breadcrumbs_follow_real_progress_without_opening_gates():
 game=Game()
 try:
  game.save['flags']=['explorer_intro']
  level=open_level(game,'explorer');art=CampaignArt(game.assets,'hombre')
  states=[]
  for stage in range(5):
   level.stage=stage
   image=pygame.Surface((960,540),pygame.SRCALPHA)
   before=set(game.save['flags'])
   art.draw_breadcrumbs(image,level,2)
   states.append(pygame.image.tobytes(image,'RGBA'))
   assert level.stage==stage and set(game.save['flags'])==before
  assert len(set(states))==5
 finally:pygame.quit()
