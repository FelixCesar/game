import pygame
import pytest
from general.core.game import Game
from niveles._08_word.escena import WordScene
from niveles._08_word.cinematicas.word_entry_scene import WordEntryScene
from niveles._08_word.enemigos.correction_stamp import CorrectionStamp


def test_stamp_warns_before_damage_and_releases_floor():
    stamp = CorrectionStamp(600, 214, {})
    assert stamp.attack_rect() is None
    stamp.update(1.05, None, None)
    assert stamp.attack_rect() == stamp.area
    stamp.update(.5, None, None)
    assert stamp.attack_rect() is None
    assert stamp.rect.size == (0, 0)


def test_boss_requires_surviving_attack_before_answer_and_rejects_spam():
    game = Game()
    level = WordScene(game)
    boss = level.bosses[0]
    boss.activate()
    assert boss.max_hp == 5
    boss.submit_typo()
    assert boss.hp == 5
    boss.update(boss.IDLE + .01, level.player, level.tilemap)
    assert boss.state == 'warn'
    boss.update(boss.WARNING + .01, level.player, level.tilemap)
    assert boss.spawned
    boss.update(boss.CAST + .01, level.player, level.tilemap)
    assert boss.can_answer
    boss.submit_typo()
    boss.submit_typo()
    assert boss.hp == 4
    pygame.quit()


@pytest.mark.parametrize('character', ('hombre', 'mujer'))
@pytest.mark.parametrize('reduced', (False, True))
def test_word_movie_freezes_level_and_skip_is_once(character, reduced):
    game = Game()
    game.save['character'] = character
    game.save['options']['reduce_effects'] = reduced
    level = WordScene(game)
    game.scenes.push(level)
    scene = WordEntryScene(game, level)
    game.scenes.push(scene)
    before = level.player.rect.copy(), [p.time for p in level.pages], level.time
    for time in (1, 3, 5, 7, 9):
        scene.time = time
        assert scene.draw_presentation(game.presentation)
    assert before == (level.player.rect, [p.time for p in level.pages], level.time)
    game.input.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)])
    scene.update(.01)
    assert game.scenes.top is level and not scene.channels
    assert game.save['flags'].count(scene.ENTRY_FLAG) == 1
    assert game.save['character'] == character
    pygame.quit()


def test_word_movie_cues_once_large_delta_and_no_continue_movie(monkeypatch):
    from general.scenes.levels import open_level
    game = Game()
    game.audio.enabled = False
    level = WordScene(game)
    game.scenes.push(level)
    scene = WordEntryScene(game, level)
    game.scenes.push(scene)
    cues = []
    monkeypatch.setattr(scene, '_play', cues.append)
    scene.update(scene.duration)
    scene.update(1)
    assert cues == [name for _, name in scene.ENTRY_CUES]
    assert game.scenes.top is level and level.time == 0
    assert isinstance(open_level(game, 'word'), WordScene)
    pygame.quit()


def test_last_phase_adds_floor_warning_and_five_marks():
    game = Game()
    level = WordScene(game)
    boss = level.bosses[0]
    boss.activate()
    boss.hp = 2
    boss.state = 'warn'
    boss.timer.stop()
    boss.update(.01, level.player, level.tilemap)
    from niveles._08_word.enemigos.correction_mark import CorrectionMark
    assert sum(isinstance(e, CorrectionMark) for e in boss.spawned) == 5
    stamp = next(e for e in boss.spawned if isinstance(e, CorrectionStamp))
    assert stamp.attack_rect() is None and stamp.once
    stamp.update(1.5, None, None)
    assert not stamp.alive and stamp.attack_rect() is None
    pygame.quit()


def test_word_desktop_entry_once_and_first_frame_hides_level():
    from niveles._05_escritorio.escena import DesktopScene
    game = Game()
    game.save['flags'] += ['desktop_intro', 'offline_done']
    desktop = DesktopScene(game)
    game.scenes.push(desktop)
    icon = next(i for i in desktop.icons if i.key == 'word')
    desktop._open(icon)
    scene = game.scenes.top
    assert isinstance(scene, WordEntryScene)
    scene.draw_presentation(game.presentation)
    assert pygame.image.tobytes(game.presentation, 'RGB') != pygame.image.tobytes(scene.frozen, 'RGB')
    scene._finish()
    game.scenes.replace(desktop)
    desktop._open(icon)
    assert isinstance(game.scenes.top, WordScene)
    pygame.quit()


def test_review_window_expires_and_wrong_answer_triggers_warning():
    game = Game()
    level = WordScene(game)
    boss = level.bosses[0]
    boss.activate()
    boss.state = 'review'
    boss.timer.start(.1)
    boss.update(.2, level.player, level.tilemap)
    assert not boss.can_answer and boss.state == 'warn'
    boss.state = 'review'
    boss.reject_word()
    assert not boss.can_answer and boss.hp == boss.max_hp
    pygame.quit()


def test_reduced_word_movie_has_stable_action_pose():
    game = Game()
    game.save['options']['reduce_effects'] = True
    scene = WordEntryScene(game, WordScene(game))
    frames = []
    for time in (4.9, 5.0):
        scene.time = time
        scene.draw_presentation(game.presentation)
        frames.append(pygame.image.tobytes(game.presentation, 'RGB'))
    assert frames[0] == frames[1]
    pygame.quit()
