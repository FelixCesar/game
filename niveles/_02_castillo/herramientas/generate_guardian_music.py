"""Tema original del Guardián: bucle menor de 16 s, sin muestras externas."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from general.core.resources import resource_path

from array import array
import math
from pathlib import Path
import random

from tools.generate_startup_audio import RATE, write

DURATION = 16
BEAT = .5


def generate(destination: Path) -> float:
    frames = RATE * DURATION
    music = array('f', [0]) * (frames * 2)

    def note(midi, beat, length, gain, pan, bass=False):
        frequency = 440 * 2 ** ((midi - 69) / 12)
        duration = length * BEAT
        start = round(beat * BEAT * RATE)
        for index in range(round(duration * RATE)):
            t = index / RATE
            envelope = min(1, t / .008, (duration - t) / .04) * math.exp(-t * 3)
            phase = math.tau * frequency * t
            value = math.sin(phase) + .25 * math.sin(phase * 3)
            if not bass:
                value += .13 * math.sin(phase * 5)
            value *= gain * envelope
            position = (start + index) % frames * 2
            music[position] += value * math.cos(pan * math.pi / 2)
            music[position + 1] += value * math.sin(pan * math.pi / 2)

    chords = ((50, 53, 57), (46, 50, 53), (43, 46, 50), (45, 49, 52))
    melody = ((74, 77, 76, 74), (70, 74, 77, 74), (79, 77, 74, 70), (73, 76, 73, 69))
    for bar, (chord, motif) in enumerate(zip(chords, melody)):
        for beat in range(8):
            note(chord[0] - 12, bar * 8 + beat, .85, .10, .5, bass=True)
            for half in range(2):
                note(chord[(beat + half) % 3] + 12, bar * 8 + beat + half * .5,
                     .42, .045, .25 if half else .75)
        for index, midi in enumerate(motif):
            note(midi, bar * 8 + index * 2, 1.5, .075, .5)
    rng = random.Random(1211)
    for beat in range(32):
        start = round(beat * BEAT * RATE)
        for index in range(round(.14 * RATE)):
            t = index / RATE
            attack = min(1, t / .003)
            kick = .11 * math.sin(math.tau * (74 * t - 95 * t * t)) * math.exp(-t * 30)
            metal = .025 * rng.uniform(-1, 1) * math.exp(-t * 55) if beat % 2 else 0
            position = (start + index) % frames * 2
            value = (kick + metal) * attack
            music[position] += value
            music[position + 1] += value
    dry = array('f', music)
    delay = round(.1875 * RATE)
    for frame in range(frames):
        source = (frame - delay) % frames * 2
        music[frame * 2] += dry[source + 1] * .12
        music[frame * 2 + 1] += dry[source] * .12
    gain = .38 / max(map(abs, music))
    write(resource_path('music/guardian.wav', destination), array('f', (value * gain for value in music)))
    return .38


if __name__ == '__main__':
    generate(Path(__file__).resolve().parents[3] / 'general/recursos')
