import pygame
import pytest
from general.core.game import Game
from general.scenes.campaign_scene import CampaignScene
open_level=CampaignScene  # Estas pruebas revisan el arte anterior, no D07.
from general.world.late_campaign_art import LateCampaignArt


def test_video_panel_tracks_ad_time_and_tab_without_advancing_either():
 game=Game()
 try:
  level=open_level(game,'youtube');art=LateCampaignArt(game.assets)
  level.stage=1;level.ad_started=0;frames=[]
  for time,tab in ((0,1),(3,1),(5,1),(5,0)):
   level.time=time;level.active_tab=tab
   image=pygame.Surface((480,270),pygame.SRCALPHA)
   art.draw_node(image,pygame.Rect(180,100,24,16),1,level,1)
   frames.append(pygame.image.tobytes(image,'RGBA'))
   assert level.time==time and level.active_tab==tab and level.stage==1
  assert len(set(frames))==4
 finally:pygame.quit()


@pytest.mark.parametrize('name',['youtube','root'])
def test_remaining_levels_checkpoint_has_active_state_and_correct_respawn(name):
 game=Game()
 try:
  level=open_level(game,name);art=LateCampaignArt(game.assets);cp=level.checkpoints[0]
  image=pygame.Surface((480,270),pygame.SRCALPHA);dest=pygame.Rect(100,130,32,32)
  art.draw_checkpoint(image,dest,cp,level,2);first=pygame.image.tobytes(image,'RGBA')
  level._activate(cp)
  image.fill((0,0,0,0));art.draw_checkpoint(image,dest,cp,level,2)
  assert first!=pygame.image.tobytes(image,'RGBA')
  assert tuple(level.player.spawn)==cp.respawn_point
 finally:pygame.quit()


def test_recovery_cue_preserves_boss_clock_and_damage_window():
 game=Game()
 try:
  level=open_level(game,'root');art=LateCampaignArt(game.assets);boss=level.bosses[0]
  boss.active=True;boss.state='recover';boss.clock=.3
  image=pygame.Surface((480,270),pygame.SRCALPHA)
  art.draw_recovery(image,boss,(2400,0),1)
  assert image.get_bounding_rect().w
  assert boss.clock==.3 and boss.state=='recover' and boss.can_be_hit(level.player)
 finally:pygame.quit()


@pytest.mark.parametrize('name',['youtube','root'])
def test_interaction_panels_leave_player_interaction_zone_clear(name):
 game=Game()
 try:
  level=open_level(game,name);art=LateCampaignArt(game.assets)
  image=pygame.Surface((480,270),pygame.SRCALPHA);dest=pygame.Rect(200,150,24,16)
  art.draw_node(image,dest,0,level,1)
  assert pygame.mask.from_surface(image.subsurface(dest)).count()<dest.w*4
 finally:pygame.quit()
