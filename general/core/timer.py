"""Temporizador reutilizable para duraciones y cooldowns."""


class Timer:
    """Cuenta atrás en segundos. `active` mientras queda tiempo."""

    def __init__(self, duration: float = 0.0) -> None:
        self.duration = duration
        self.remaining = 0.0

    def start(self, duration: float | None = None) -> None:
        if duration is not None:
            self.duration = duration
        self.remaining = self.duration

    def stop(self) -> None:
        self.remaining = 0.0

    def update(self, dt: float) -> None:
        self.remaining = max(0.0, self.remaining - dt)

    @property
    def active(self) -> bool:
        return self.remaining > 0.0
