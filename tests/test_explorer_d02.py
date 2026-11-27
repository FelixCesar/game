import pygame
from general.entities.entity import Entity
from niveles._12_explorador.enemigos.collector import Collector
from general.world.tilemap import Tilemap
from general.core.game import Game
from general.scenes.levels import open_level


def corridor(wall=False):
 layers={name:[[None]*40 for _ in range(20)] for name in ('solid','platforms','glitch_walls','hazards')}
 layers['solid'][18]=[True]*40
 if wall:
  for row in range(10,18):layers['solid'][row][9]=True
 return Tilemap(40,20,layers)


def test_collector_needs_clear_sight_and_announces_attack_before_damage():
 enemy=Collector(80,266,{});player=Entity(190,274,10,14);world=corridor(True)
 for _ in range(90):enemy.update(1/60,player,world)
 assert enemy.state=='patrol'
 enemy=Collector(80,266,{});world=corridor();player.rect.x=140;player.pos.x=140
 states=set()
 for _ in range(240):
  enemy.update(1/60,player,world);states.add(enemy.state)
  if enemy.state!='attack':assert enemy.attack_rect() is None
 assert {'scan','chase','warn','attack','recover'}<=states
 enemy.take_hit(1)
 assert enemy.hp==1 and enemy.state=='recover'
 enemy.take_hit(1)
 assert not enemy.alive and enemy.attack_rect() is None


def test_distinct_room_sources_and_native_enemy_preserve_game_geometry():
 game=Game()
 try:
  level=open_level(game,'explorer');assert level.draw_presentation(game.presentation)
  art=level.explorer_art
  assert len(art.backgrounds)==6 and len(art.collector_art.frames)==8
  assert len({pygame.image.tobytes(frame,'RGB') for frame in art.backgrounds.values()})==6
  assert any(isinstance(e,Collector) for e in level.enemies)
  boxes=[e.rect.copy() for e in level.enemies]
  for time in (0,.3,.7):
   level.time=time;level.draw_presentation(game.presentation)
   assert boxes==[e.rect for e in level.enemies]
  level.retry();assert level.room=='inicio'
 finally:pygame.quit()


def test_collector_defeat_stops_damage_and_retry_restores_the_encounter():
 game=Game()
 try:
  level=open_level(game,'explorer');game.scenes.replace(level)
  enemy=next(e for e in level.enemies if isinstance(e,Collector))
  enemy.take_hit(enemy.hp);level._combat(0)
  assert enemy not in level.enemies and enemy.attack_rect() is None
  assert len(level.collector_defeats)==1
  from general.scenes.pause_scene import PauseScene
  game.scenes.push(PauseScene(game,level))
  before=level.collector_defeats[:]
  level.update(2)
  assert level.collector_defeats==before
  game.scenes.pop();level.retry()
  assert not level.collector_defeats and any(isinstance(e,Collector) for e in level.enemies)
 finally:pygame.quit()
