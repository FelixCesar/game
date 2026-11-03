"""Barra de estabilidad ("integridad del archivo"): coste, regeneración y micro-errores."""

import random

import settings as s
from src.core.timer import Timer

MICRO_ERRORS = ("invert", "skip")  # controles ←/→ invertidos o la pantalla salta 2 frames


class Stability:
    def __init__(self, rng: random.Random | None = None) -> None:
        self.value = float(s.STABILITY_MAX)
        self.rng = rng or random.Random()
        self.regen_delay = Timer(s.STABILITY_REGEN_DELAY)
        self.micro_clock = 0.0
        self.micro_timer = Timer(s.MICRO_ERROR_TIME)
        self.micro_error: str | None = None

    @property
    def unstable(self) -> bool:
        return self.value < s.STABILITY_UNSTABLE

    def spend(self, cost: float) -> bool:
        """Resta el coste. Devuelve True si la barra llegó a 0 (Pix queda aturdido)."""
        self.value = max(0.0, self.value - cost)
        self.regen_delay.start()
        return self.value == 0

    def update(self, dt: float) -> None:
        self.regen_delay.update(dt)
        if not self.regen_delay.active:
            self.value = min(float(s.STABILITY_MAX), self.value + s.STABILITY_REGEN * dt)

        self.micro_timer.update(dt)
        if not self.micro_timer.active:
            self.micro_error = None
        if not self.unstable:
            self.micro_clock = 0.0
            return
        self.micro_clock += dt
        if self.micro_clock >= s.MICRO_ERROR_INTERVAL:
            self.micro_clock -= s.MICRO_ERROR_INTERVAL
            if self.rng.random() < s.MICRO_ERROR_CHANCE:
                self.micro_error = self.rng.choice(MICRO_ERRORS)
                self.micro_timer.start()
