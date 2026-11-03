"""Mapeo de teclado y gamepad a acciones abstractas con estados pressed / held / released."""

import pygame

# Controles de MECANICAS.md. `up` también sirve para interactuar; `confirm` es para menús.
KEYS: dict[str, set[int]] = {
    "left": {pygame.K_LEFT, pygame.K_a},
    "right": {pygame.K_RIGHT, pygame.K_d},
    "up": {pygame.K_UP, pygame.K_w},
    "down": {pygame.K_DOWN, pygame.K_s},
    "jump": {pygame.K_SPACE, pygame.K_z},
    "attack": {pygame.K_x, pygame.K_j},
    "dash": {pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_k},
    "glitch": {pygame.K_c, pygame.K_l},
    "prev_glitch": {pygame.K_q},
    "next_glitch": {pygame.K_e},
    "pause": {pygame.K_ESCAPE, pygame.K_p},
    "confirm": {pygame.K_RETURN, pygame.K_SPACE, pygame.K_z},
}
KEYS["interact"] = KEYS["up"]

# Botones con el mapeo XInput (mandos de Xbox y la mayoría en Windows)
BUTTONS: dict[str, set[int]] = {
    "jump": {0},
    "confirm": {0},
    "dash": {1},
    "attack": {2},
    "glitch": {3},
    "prev_glitch": {4},
    "next_glitch": {5},
    "pause": {7},
}

ACTIONS = tuple(KEYS)
STICK_DEADZONE = 0.5


class Input:
    """Llamar a `update(events)` una vez por frame antes de que las escenas lean el estado."""

    def __init__(self) -> None:
        self._keys: set[int] = set()
        self._buttons: set[int] = set()
        self._axis: set[str] = set()  # direcciones del stick o la cruceta
        self._pressed: set[str] = set()
        self._released: set[str] = set()
        self._pads: dict[int, pygame.joystick.JoystickType] = {}

    def held(self, action: str) -> bool:
        return bool(
            KEYS[action] & self._keys
            or BUTTONS.get(action, set()) & self._buttons
            or action in self._axis
            or (action == "interact" and "up" in self._axis)
        )

    def pressed(self, action: str) -> bool:
        return action in self._pressed

    def released(self, action: str) -> bool:
        return action in self._released

    def axis_x(self) -> int:
        """-1, 0 o 1 según izquierda/derecha."""
        return int(self.held("right")) - int(self.held("left"))

    def update(self, events: list[pygame.event.Event]) -> None:
        self._pressed.clear()
        self._released.clear()
        for event in events:
            self._process(event)
        self._change(self._poll_pads)

    def _process(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            self._change(lambda: self._keys.add(event.key))
        elif event.type == pygame.KEYUP:
            self._change(lambda: self._keys.discard(event.key))
        elif event.type == pygame.JOYBUTTONDOWN:
            self._change(lambda: self._buttons.add(event.button))
        elif event.type == pygame.JOYBUTTONUP:
            self._change(lambda: self._buttons.discard(event.button))
        elif event.type == pygame.JOYDEVICEADDED:
            pad = pygame.joystick.Joystick(event.device_index)
            self._pads[pad.get_instance_id()] = pad
        elif event.type == pygame.JOYDEVICEREMOVED:
            self._pads.pop(event.instance_id, None)

    def _change(self, apply) -> None:
        """Aplica un cambio de estado y registra qué acciones empezaron o dejaron de estar activas."""
        before = {a for a in ACTIONS if self.held(a)}
        apply()
        after = {a for a in ACTIONS if self.held(a)}
        self._pressed |= after - before
        self._released |= before - after

    def _poll_pads(self) -> None:
        axis: set[str] = set()
        for pad in self._pads.values():
            x, y = (pad.get_axis(0), pad.get_axis(1)) if pad.get_numaxes() >= 2 else (0.0, 0.0)
            hx, hy = pad.get_hat(0) if pad.get_numhats() else (0, 0)
            if x < -STICK_DEADZONE or hx < 0:
                axis.add("left")
            if x > STICK_DEADZONE or hx > 0:
                axis.add("right")
            if y < -STICK_DEADZONE or hy > 0:  # en el hat, arriba es +1
                axis.add("up")
            if y > STICK_DEADZONE or hy < 0:
                axis.add("down")
        self._axis = axis
