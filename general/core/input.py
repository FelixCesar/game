"""Mapeo de teclado y gamepad a acciones abstractas con estados pressed / held / released."""
import settings as s

import pygame

# Teclas de movimiento, combate y menús. `up` también sirve para interactuar; `confirm` es para menús.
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
    "video_pause": {pygame.K_t},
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
    "video_pause": {6},
}

ACTIONS = tuple(KEYS)
STICK_DEADZONE = s.ZONA_MUERTA_PALANCA


class Input:
    """Llamar a `update(events)` una vez por frame antes de que las escenas lean el estado."""

    def __init__(self) -> None:
        self._keys: set[int] = set()
        self._buttons: dict[int, set[int]] = {}
        self._axis: set[str] = set()  # direcciones del stick o la cruceta
        self._pressed: set[str] = set()
        self._released: set[str] = set()
        self._pads: dict[int, pygame.joystick.JoystickType] = {}
        self.focused = True

    def held(self, action: str) -> bool:
        return bool(
            KEYS[action] & self._keys
            or any(BUTTONS.get(action, set()) & buttons for buttons in self._buttons.values())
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
        if self.focused:
            self._change(self._poll_pads)

    def _process(self, event: pygame.event.Event) -> None:
        if event.type == pygame.WINDOWFOCUSLOST:
            self.focused = False
            self._change(self._clear_held)
            self._pressed.clear()
        elif event.type == pygame.WINDOWFOCUSGAINED:
            self.focused = True
        elif event.type == pygame.KEYDOWN and self.focused:
            self._change(lambda: self._keys.add(event.key))
        elif event.type == pygame.KEYUP:
            self._change(lambda: self._keys.discard(event.key))
        elif event.type == pygame.JOYBUTTONDOWN and self.focused:
            device = getattr(event, 'instance_id', getattr(event, 'joy', 0))
            self._change(lambda: self._buttons.setdefault(device, set()).add(event.button))
        elif event.type == pygame.JOYBUTTONUP:
            device = getattr(event, 'instance_id', getattr(event, 'joy', 0))
            self._change(lambda: self._buttons.get(device, set()).discard(event.button))
        elif event.type == pygame.JOYDEVICEADDED:
            pad = pygame.joystick.Joystick(event.device_index)
            self._pads[pad.get_instance_id()] = pad
        elif event.type == pygame.JOYDEVICEREMOVED:
            self._pads.pop(event.instance_id, None)
            self._change(lambda: self._buttons.pop(event.instance_id, None))

    def _change(self, apply) -> None:
        """Aplica un cambio y registra qué acciones empezaron o dejaron de estar activas."""
        before = {a for a in ACTIONS if self.held(a)}
        apply()
        after = {a for a in ACTIONS if self.held(a)}
        self._pressed |= after - before
        self._released |= before - after

    def _clear_held(self) -> None:
        self._keys.clear()
        self._buttons.clear()
        self._axis.clear()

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
