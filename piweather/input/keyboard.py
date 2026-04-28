from piweather.input.base import Action, InputHandler

try:
    import pygame

    _PYGAME_AVAILABLE = True
except ImportError:
    _PYGAME_AVAILABLE = False


class KeyboardInput(InputHandler):
    def __init__(self) -> None:
        if not _PYGAME_AVAILABLE:
            raise RuntimeError(
                "pygame is not installed. Install it with: pip install pygame"
            )

    def poll(self) -> list[Action]:
        if not _PYGAME_AVAILABLE:
            return []

        actions: list[Action] = []

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                actions.append(Action.QUIT)
            elif event.type == pygame.KEYDOWN:
                key = event.key
                if key == pygame.K_UP:
                    actions.append(Action.VIEW_NEXT)
                elif key == pygame.K_DOWN:
                    actions.append(Action.VIEW_PREV)
                elif key == pygame.K_RIGHT:
                    actions.append(Action.LOC_NEXT)
                elif key == pygame.K_LEFT:
                    actions.append(Action.LOC_PREV)
                elif key in (pygame.K_SPACE, pygame.K_RETURN):
                    actions.append(Action.REFRESH)
                elif key == pygame.K_1:
                    actions.append(Action.TOGGLE_UNITS)
                elif key == pygame.K_2:
                    actions.append(Action.TOGGLE_BRIGHTNESS)
                elif key == pygame.K_3:
                    actions.append(Action.TOGGLE_THEME)
                elif key in (pygame.K_q, pygame.K_ESCAPE):
                    actions.append(Action.QUIT)

        return actions

    def close(self) -> None:
        pass
