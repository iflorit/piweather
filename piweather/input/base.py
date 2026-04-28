from enum import Enum, auto


class Action(Enum):
    VIEW_NEXT = auto()
    VIEW_PREV = auto()
    LOC_NEXT = auto()
    LOC_PREV = auto()
    REFRESH = auto()
    TOGGLE_UNITS = auto()
    TOGGLE_BRIGHTNESS = auto()
    TOGGLE_THEME = auto()
    QUIT = auto()


class InputHandler:
    def poll(self) -> list[Action]:
        return []

    def close(self) -> None:
        pass
