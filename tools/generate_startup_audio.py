"""Tema original de entrada y señales de interfaz; síntesis sin muestras externas."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from general.core.resources import resource_path

from array import array
import math
from pathlib import Path
import random
import sys
import wave

RATE = 22050
TEMPO = 84
BEAT = 60 / TEMPO
BEATS = 32


def write(path: Path, samples: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = array('h', (round(max(-.95, min(.95, value)) * 32767) for value in samples))
    if sys.byteorder != 'little':
        pcm.byteswap()
    with wave.open(str(path), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        output.writeframes(pcm.tobytes())


def generate(destination: Path) -> None:
    frames = round(RATE * BEAT * BEATS)
    music = array('f', [0]) * (frames * 2)

    def note(midi, start, beats, gain, pan, pad=False):
        frequency = 440 * 2 ** ((midi - 69) / 12)
        duration = beats * BEAT
        offset = round(start * BEAT * RATE)
        for index in range(round(duration * RATE)):
            t = index / RATE
            envelope = min(1, t / (.24 if pad else .006), (duration - t) / .09)
            if not pad:
                envelope *= math.exp(-t * 3.5)
            phase = math.tau * frequency * t
            value = math.sin(phase) + (.12 if pad else .23) * math.sin(phase * 3) / 3
            value *= gain * envelope
            position = ((offset + index) % frames) * 2
            music[position] += value * math.cos(pan * math.pi / 2)
            music[position + 1] += value * math.sin(pan * math.pi / 2)

    chords = ((50, 53, 57), (46, 50, 53), (53, 57, 60), (48, 52, 55))
    motifs = ((74, 77, 81, 77, 76, 74, 69, 72), (70, 74, 77, 74, 72, 70, 65, 69),
              (77, 81, 84, 81, 79, 77, 72, 76), (72, 76, 79, 76, 74, 72, 67, 69))
    for bar, (chord, melody) in enumerate(zip(chords, motifs)):
        for voice, midi in enumerate(chord):
            note(midi, bar * 8, 9, .045, .2 + voice * .3, pad=True)
        for beat in range(0, 8, 2):
            note(chord[0] - 12, bar * 8 + beat, 1.7, .09, .5)
        for index, (midi, beat) in enumerate(zip(melody, (0, 1, 2.5, 3, 4, 5.5, 6, 7))):
            note(midi, bar * 8 + beat, 1.7, .11, .3 if index % 2 else .7)
    rng = random.Random(1108)
    for beat in (7.5, 15.5, 23.5, 31.5):
        for index in range(round(.035 * RATE)):
            value = .009 * rng.uniform(-1, 1) * (1 - index / (.035 * RATE))
            position = (round(beat * BEAT * RATE) + index) % frames
            music[position * 2] += value
            music[position * 2 + 1] -= value
    dry = array('f', music)
    for delay, gain in ((.21, .13), (.43, .07)):
        offset = round(delay * RATE)
        for frame in range(frames):
            source = ((frame - offset) % frames) * 2
            music[frame * 2] += dry[source + 1] * gain
            music[frame * 2 + 1] += dry[source] * gain
    gain = .42 / max(map(abs, music))
    write(resource_path('music/title.wav', destination), array('f', (value * gain for value in music)))

    for name, duration, frequency in (('move', .065, 880), ('confirm', .22, 660),
                                      ('back', .13, 520)):
        sound = array('f')
        for index in range(round(duration * RATE)):
            t = index / RATE
            phase = frequency * t
            phase += (600 if name == 'confirm' else -500 if name == 'back' else 0) * t * t
            value = .10 * math.sin(math.tau * phase) * min(1, t / .004)
            value *= math.exp(-t * 20) * min(1, (duration - t) / .01)
            sound.extend((value, value))
        write(resource_path(f'sounds/ui_{name}.wav', destination), sound)


if __name__ == '__main__':
    generate(Path(__file__).resolve().parents[1] / 'general/recursos')
