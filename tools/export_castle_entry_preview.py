"""Captura la llegada real al castillo sin modificar la partida del usuario."""

import argparse
from array import array
import os
from pathlib import Path
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from general.core.resources import resource_path
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame
from PIL import Image

from niveles._02_castillo.cinematicas.castle_entry_scene import CastleEntryScene
from niveles._02_castillo.cinematicas.guardian_intro_scene import GuardianIntroScene
from niveles._02_castillo.cinematicas.guardian_defeat_scene import GuardianDefeatScene
from niveles._05_escritorio.cinematicas.crash_scene import CrashScene
from general.core.game import Game
from general.scenes.level_scene import LevelScene

FOTOGRAMAS_SEGUNDO = 20
PREVIEW_SIZE = (640, 360)


def mix_effects(target: Path, events, duration: float) -> float:
    from tools.generate_startup_audio import RATE, write

    mixed = array('f', [0]) * (round(duration * RATE) * 2)
    for at, name in events:
        with wave.open(str(resource_path(Path('sounds') / name)), 'rb') as source:
            channels = source.getnchannels()
            assert channels in (1, 2) and source.getsampwidth() == 2 and source.getframerate() == RATE
            samples = array('h', source.readframes(source.getnframes()))
            if sys.byteorder != 'little':
                samples.byteswap()
        offset = round(at * RATE)
        for frame in range(min(len(samples) // channels, len(mixed) // 2 - offset)):
            for channel in range(2):
                mixed[(offset + frame) * 2 + channel] += samples[frame * channels + min(channel, channels - 1)] / 32767 * .8
    peak = max(map(abs, mixed))
    assert peak < .95
    write(target, mixed)
    return peak


def mix_guardian_audio(target: Path) -> float:
    from tools.generate_startup_audio import RATE, write

    total = round(GuardianIntroScene.DURATION * RATE)
    mixed = array('f', [0]) * (total * 2)

    def read(path):
        with wave.open(str(resource_path(path)), 'rb') as source:
            assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, RATE)
            samples = array('h', source.readframes(source.getnframes()))
            if sys.byteorder != 'little':
                samples.byteswap()
            return samples

    room = read('sounds/castle_ambience.wav')
    music = read(f'music/{GuardianIntroScene.MUSIC}')
    for frame in range(total):
        time = frame / RATE
        ambience_gain = .8 * max(0, min(1, (15.2 - time) / .8))
        for channel in range(2):
            mixed[frame * 2 + channel] = room[(frame * 2 + channel) % len(room)] / 32767 * ambience_gain
            if time >= GuardianIntroScene.MUSIC_AT:
                index = (frame - round(GuardianIntroScene.MUSIC_AT * RATE)) * 2 + channel
                mixed[frame * 2 + channel] += music[index % len(music)] / 32767 * .7
    for at, name in GuardianIntroScene.CUES:
        offset = round(at * RATE) * 2
        for index, value in enumerate(read(f'sounds/{name}')):
            if offset + index < len(mixed):
                mixed[offset + index] += value / 32767 * .8
    peak = max(map(abs, mixed))
    assert peak < .95, 'Mezcla sin margen de volumen'
    write(target, mixed)
    return peak


def export(guardian: bool = False, defeat: bool = False) -> None:
    folder = 'guardian_defeat' if defeat else 'guardian_intro' if guardian else 'castillo_entrada'
    target = ROOT / 'tasks/evidence' / folder
    target.mkdir(parents=True, exist_ok=True)
    previous = os.environ.get('NULL_SAVE_DIR')
    try:
        with tempfile.TemporaryDirectory(prefix='null_castle_review_') as directory:
            os.environ['NULL_SAVE_DIR'] = directory
            game = Game()
            game.save['character'] = 'mujer'
            if guardian or defeat:
                game.save['level'] = 'level2'
                level = LevelScene(game, 'level2')
                boss = level.bosses[0]
                level.player.rect.midbottom = (boss.rect.left - 64, boss.rect.bottom)
                level.player.pos.update(level.player.rect.topleft)
                level.player.on_ground = True
                game.scenes.push(level)
                game.input.update([])
                if defeat:
                    boss.take_hit(boss.hp)
                    level._on_enemy_killed(boss)
                else:
                    game.scenes.update(1 / 60)
            else:
                pradera = LevelScene(game, 'level1')
                game.scenes.push(pradera)
                pradera._go('level2')
            scene = game.scenes.top
            expected = GuardianDefeatScene if defeat else GuardianIntroScene if guardian else CastleEntryScene
            assert isinstance(scene, expected)
            before = scene.level.player.rect.copy()
            frames = []
            moments = ((0, .7, 2, 4.5, 6.8, 8.4, 10.5) if defeat else
                       (0, 1.4, 3, 6, 7.8, 8.4, 10, 12.5, 15.2, 17.7) if guardian else
                       (0, 1.8, 4.2, 5.4, 6.8, 8, 8.7, 10.2, 13.6))
            captures = {round(at * FOTOGRAMAS_SEGUNDO): round(at * 10) for at in moments}
            for index in range(round(scene.DURATION * FOTOGRAMAS_SEGUNDO)):
                game.input.update([])
                game.scenes.draw(game.surface, game.presentation)
                if index in captures:
                    pygame.image.save(game.presentation, target / f'plano_{captures[index]}.png')
                image = pygame.transform.scale(game.presentation, PREVIEW_SIZE)
                frames.append(Image.frombytes('RGB', image.size,
                                             pygame.image.tobytes(image, 'RGB')))
                game.scenes.update(1 / FOTOGRAMAS_SEGUNDO)
            assert game.scenes.top is scene.level and not scene.channels
            assert scene.level.time == 0 and scene.level.player.rect == before
            assert scene.FLAG in game.save['flags']
            if guardian:
                assert scene.boss.active and scene.boss.attack_rect() is None
                game.scenes.draw(game.surface, game.presentation)
                pygame.image.save(game.presentation, target / 'combate.png')
            if defeat:
                assert not scene.boss.alive and not scene.level.bosses
                # Captura también la salida existente, con la misma partida temporal.
                player = scene.level.player
                player.rect.midbottom = (scene.level.exits[0].rect.centerx, boss.rect.bottom)
                player.pos.update(player.rect.topleft)
                scene.level.camera.update(player.rect, 0, snap=True)
                scene.level.banner.stop()
                events = []
                preview_time = 0
                play_sfx = game.audio.play_sfx
                def record(name):
                    events.append((preview_time, name))
                    play_sfx(name)
                game.audio.play_sfx = record
                scene.level._go('crash')
                crash = game.scenes.top
                captured = set()
                stage_frames = 0
                last_stage = None
                for _ in range(400):
                    if game.scenes.top is not crash:
                        break
                    assert isinstance(crash, CrashScene)
                    stage_frames = stage_frames + 1 if crash.step == last_stage else 0
                    last_stage = crash.step
                    game.input.update([])
                    game.scenes.draw(game.surface, game.presentation)
                    capture_at = 20 if crash.step in ('freeze', 'window') else 4 if crash.step == 'land' else 6
                    if stage_frames == capture_at and crash.step not in captured:
                        pygame.image.save(game.presentation, target / f'escritorio_{crash.step}.png')
                        captured.add(crash.step)
                    if crash.step == 'hello' and crash.timer.remaining < .4 and 'control' not in captured:
                        pygame.image.save(game.presentation, target / 'escritorio_control.png')
                        captured.add('control')
                    frame = pygame.transform.scale(game.presentation, PREVIEW_SIZE)
                    frames.append(Image.frombytes('RGB', frame.size, pygame.image.tobytes(frame, 'RGB')))
                    preview_time += 1 / FOTOGRAMAS_SEGUNDO
                    game.scenes.update(1 / FOTOGRAMAS_SEGUNDO)
                assert game.save['level'] == 'desktop' and game.scenes.top is not crash
                assert sum(name == 'intro_grab.wav' for _, name in events) == 1
            # Una paleta compartida evita que el fondo cambie de color entre fotogramas.
            samples = Image.new('RGB', (PREVIEW_SIZE[0], PREVIEW_SIZE[1] * 4))
            for row, fraction in enumerate((0, .35, .7, .95)):
                samples.paste(frames[round((len(frames) - 1) * fraction)], (0, row * PREVIEW_SIZE[1]))
            palette = samples.quantize(colors=256, dither=Image.Dither.NONE)
            indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
            indexed[0].save(target / 'entrada.gif', save_all=True, append_images=indexed[1:],
                            duration=1000 // FOTOGRAMAS_SEGUNDO, loop=0, optimize=True)
            if defeat:
                cut = round(GuardianDefeatScene.DURATION * FOTOGRAMAS_SEGUNDO)
                indexed[cut].save(target / 'caida_primera_persona.gif', save_all=True,
                                  append_images=indexed[cut + 1:], duration=1000 // FOTOGRAMAS_SEGUNDO,
                                  loop=0, optimize=True)
                from tools.export_prologue_preview import write_player
                player_dir = target / 'caida_player'
                player_dir.mkdir(exist_ok=True)
                exit_frames = frames[cut:]
                for start in range(0, len(exit_frames), 12):
                    strip = Image.new('RGB', (PREVIEW_SIZE[0] * 12, PREVIEW_SIZE[1]))
                    for column, frame in enumerate(exit_frames[start:start + 12]):
                        strip.paste(frame, (column * PREVIEW_SIZE[0], 0))
                    strip.save(player_dir / f'strip_{start // 12:02}.png')
                peak = mix_effects(player_dir / 'mezcla.wav', events, len(exit_frames) / FOTOGRAMAS_SEGUNDO)
                write_player(player_dir, len(exit_frames), (len(exit_frames) + 11) // 12, FOTOGRAMAS_SEGUNDO, 'Rescate de Pix')
                print(f'Vista con sonido: {player_dir / "index.html"}; pico {peak:.3f}')
            if guardian:
                from tools.export_prologue_preview import write_player
                for start in range(0, len(frames), 12):
                    strip = Image.new('RGB', (PREVIEW_SIZE[0] * 12, PREVIEW_SIZE[1]))
                    for column, frame in enumerate(frames[start:start + 12]):
                        strip.paste(frame, (column * PREVIEW_SIZE[0], 0))
                    strip.save(target / f'strip_{start // 12:02}.png')
                peak = mix_guardian_audio(target / 'mezcla.wav')
                write_player(target, len(frames), (len(frames) + 11) // 12, FOTOGRAMAS_SEGUNDO, 'Guardián')
                print(f'Vista sincronizada: {target / "index.html"}; pico {peak:.3f}')
            print(f'Entrada visual sin audio: {target / "entrada.gif"}')
    finally:
        pygame.quit()
        if previous is None:
            os.environ.pop('NULL_SAVE_DIR', None)
        else:
            os.environ['NULL_SAVE_DIR'] = previous


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--guardian', action='store_true')
    mode.add_argument('--defeat', action='store_true')
    args = parser.parse_args()
    export(args.guardian, args.defeat)
