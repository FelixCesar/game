import pygame
import pytest
from general.world.act1_enemy_art import enemy_motion


def test_motion_has_anticipation_impact_and_recovery_without_changing_hitboxes():
    patrol = [enemy_motion(True, 'patrol', t) for t in (0, .25, .5)]
    assert len(set(patrol)) == 3
    warn = enemy_motion(True, 'warn', .8)
    strike = enemy_motion(True, 'strike', .12)
    assert warn[0] < 0 < strike[0]
    dive = enemy_motion(False, 'dive', .2)
    impact = enemy_motion(False, 'rest', 0)
    recovered = enemy_motion(False, 'rest', 1.1)
    assert dive[3] > 1 and impact[3] < 1
    assert recovered == (0, 0, 1, 1)


@pytest.mark.parametrize('warden,state', [(True,'patrol'), (True,'warn'), (True,'strike'), (False,'hover'), (False,'dive'), (False,'rest')])
def test_reduced_motion_keeps_the_original_silhouette(warden, state):
    assert enemy_motion(warden, state, .2, True) == (0, 0, 1, 1)


def test_drawing_moves_only_the_art_and_is_deterministic():
    from general.core.game import Game
    from general.world.act1_enemy_art import Act1EnemyArt
    from niveles._03_mazmorra.enemigos.seal_warden import SealWarden
    game = Game()
    try:
        art = Act1EnemyArt(game.assets)
        enemy = SealWarden(100,100,{})
        before = enemy.rect.copy()
        images = []
        for clock in (0,.25,.5):
            enemy.clock = clock
            canvas = pygame.Surface((640,360),pygame.SRCALPHA)
            art.draw(canvas,enemy,(0,0),2,False)
            images.append(pygame.image.tobytes(canvas,'RGBA'))
        assert len(set(images)) == 3
        assert enemy.rect == before
        canvas.fill((0,0,0,0))
        art.draw(canvas,enemy,(0,0),2,False)
        assert pygame.image.tobytes(canvas,'RGBA') == images[-1]
    finally:
        pygame.quit()
