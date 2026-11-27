import pygame
import pytest
from general.core.game import Game
from niveles._05_escritorio.escena import DesktopScene,COMPLETION
from niveles._10_papelera.escena import RecycleScene
from general.scenes.dialog_scene import DialogScene


def test_objective_advances_through_available_apps_and_stops_after_papelera():
    game=Game();game.save['flags']=['desktop_intro'];scene=DesktopScene(game)
    for flag,target in ((None,'notepad'),('notepad_done','chrome'),('offline_done','word'),
                        ('word_done','excel'),('excel_done','recycle_bin'),('recycle_done','spotify'),('spotify_route_done','spotify'),('spotify_done','explorer'),
                        ('explorer_done','whatsapp'),('whatsapp_done','youtube'),('youtube_done','root'),('root_done',None)):
        if flag:game.save['flags'].append(flag)
        icon=scene._guide_target()
        assert (icon.key if icon else None)==target
    assert all(flag in game.save['flags'] for flag in COMPLETION.values())
    pygame.quit()


@pytest.mark.parametrize('character',['hombre','mujer'])
@pytest.mark.parametrize('reduced',[False,True])
def test_completed_desktop_draws_without_mutating_world_and_apps_remain_accessible(character,reduced):
    game=Game();game.save['flags']=['desktop_intro',*COMPLETION.values()]
    game.save['character']=character;game.save['options']['reduce_effects']=reduced
    scene=DesktopScene(game);game.scenes.push(scene)
    before=(scene.player.rect.copy(),list(game.save['flags']),[(i.key,i.target,i.rect.copy()) for i in scene.icons])
    assert scene.draw_presentation(game.presentation)
    scene.draw(game.surface)
    assert before==(scene.player.rect,list(game.save['flags']),[(i.key,i.target,i.rect) for i in scene.icons])
    assert scene._guide_target() is None
    assert any(text=='Completado' for text,_,_ in scene.icon_art.labels)
    icon=next(i for i in scene.icons if i.key=='spotify')
    assert icon.target=='spotify'
    from niveles._11_spotify.escena import SpotifyScene
    scene._open(icon);assert isinstance(game.scenes.top,SpotifyScene)
    game.scenes.replace(scene)
    scene._open(next(i for i in scene.icons if i.key=='recycle_bin'))
    assert isinstance(game.scenes.top,RecycleScene)
    pygame.quit()
