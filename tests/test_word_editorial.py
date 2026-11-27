import pygame
from general.core.game import Game
from niveles._08_word.escena import WordScene
from niveles._08_word.arte.word_art import WordArt
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp


def test_revising_each_section_changes_manuscript_and_platform_text():
    game=Game();level=WordScene(game);art=WordArt(game.assets,'hombre')
    for index,seal in enumerate(level.seals):
        x=seal.rect.x-200
        before=art.platform_text(level,x)
        assert before not in ('andamio','salto','saltar','subir')
        level._erase_revision(seal)
        assert art.platform_text(level,x)!=before
    image=pygame.Surface((480,270));before=level.player.rect.copy()
    art.draw(image,level)
    assert level.player.rect==before
    pygame.quit()


def test_stamp_has_distinct_warning_impact_and_retreat_without_changing_hitbox():
    game=Game();art=WordArt(game.assets,'hombre');stamp=CorrectionStamp(150,214,{})
    frames=[];area=stamp.area.copy()
    for time in (.2,.9,1.1,1.55,2):
        stamp.time=time;image=pygame.Surface((480,270),pygame.SRCALPHA)
        art.draw_stamp(image,stamp,(0,0),False)
        frames.append(pygame.image.tobytes(image,'RGBA'))
        assert stamp.area==area and stamp.rect.size==(0,0) and stamp.time==time
    assert len(set(frames))==5
    stamp.time=.2;assert stamp.attack_rect() is None
    stamp.time=1.1;assert stamp.attack_rect()==area
    stamp.time=1.55;assert stamp.attack_rect() is None
    pygame.quit()
