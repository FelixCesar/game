"""Sacudida de cámara con decaimiento lineal."""

import random

from general.core.timer import Timer


class ScreenShake:
    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.timer = Timer()
        self.intensity = 0.0

    def start(self, intensity: float, duration: float) -> None:
        if not self.timer.active or intensity >= self.intensity:  # gana la sacudida más fuerte
            self.intensity = intensity
            self.timer.start(duration)

    def update(self, dt: float) -> None:
        self.timer.update(dt)

    @property
    def offset(self) -> tuple[int, int]:
        if not self.timer.active:
            return 0, 0
        amp = round(self.intensity * self.timer.remaining / self.timer.duration)
        return self.rng.randint(-amp, amp), self.rng.randint(-amp, amp)
