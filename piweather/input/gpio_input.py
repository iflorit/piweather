import collections

from piweather.input.base import Action, InputHandler

try:
    from gpiozero import Button as _Button

    _GPIOZERO_AVAILABLE = True
except ImportError:
    _Button = None  # type: ignore[assignment]
    _GPIOZERO_AVAILABLE = False

# BCM pin assignments for Waveshare 1.3" HAT joystick + keys
_PIN_UP = 6
_PIN_DOWN = 19
_PIN_LEFT = 5
_PIN_RIGHT = 26
_PIN_PRESS = 13
_PIN_KEY1 = 21
_PIN_KEY2 = 20
_PIN_KEY3 = 16


class GpioInput(InputHandler):
    def __init__(self) -> None:
        if not _GPIOZERO_AVAILABLE:
            raise RuntimeError(
                "gpiozero package is not installed. "
                "Install it with: pip install gpiozero  (Pi only)"
            )

        self._queue: collections.deque[Action] = collections.deque()

        def _push(action: Action):
            def _cb():
                self._queue.append(action)

            return _cb

        self._buttons = [
            _Button(_PIN_UP, pull_up=True),
            _Button(_PIN_DOWN, pull_up=True),
            _Button(_PIN_LEFT, pull_up=True),
            _Button(_PIN_RIGHT, pull_up=True),
            _Button(_PIN_PRESS, pull_up=True),
            _Button(_PIN_KEY1, pull_up=True),
            _Button(_PIN_KEY2, pull_up=True),
            _Button(_PIN_KEY3, pull_up=True),
        ]
        mappings = [
            Action.VIEW_NEXT,
            Action.VIEW_PREV,
            Action.LOC_PREV,
            Action.LOC_NEXT,
            Action.REFRESH,
            Action.TOGGLE_UNITS,
            Action.TOGGLE_BRIGHTNESS,
            Action.TOGGLE_THEME,
        ]
        for btn, action in zip(self._buttons, mappings):
            btn.when_pressed = _push(action)

    def poll(self) -> list[Action]:
        actions: list[Action] = []
        while self._queue:
            actions.append(self._queue.popleft())
        return actions

    def close(self) -> None:
        for btn in getattr(self, "_buttons", []):
            btn.close()
