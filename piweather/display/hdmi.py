from piweather.display.base import Display

try:
    import pygame

    _PYGAME_AVAILABLE = True
except ImportError:
    _PYGAME_AVAILABLE = False


class HdmiDisplay(Display):
    def __init__(self, scale: int = 2) -> None:
        if not _PYGAME_AVAILABLE:
            raise RuntimeError(
                "pygame is not installed. Install it with: pip install pygame"
            )
        self._scale = scale
        self._width = 240 * scale
        self._height = 240 * scale
        self._brightness = 1.0

        pygame.init()
        self._screen = pygame.display.set_mode((self._width, self._height))
        pygame.display.set_caption("piweather")

    def show(self, image) -> None:
        # Pillow image → pygame surface
        rgb_image = image.convert("RGB")
        scaled = rgb_image.resize((self._width, self._height))
        data = scaled.tobytes()
        surf = pygame.image.frombuffer(data, (self._width, self._height), "RGB")

        if self._brightness < 1.0:
            dark = pygame.Surface((self._width, self._height))
            dark.set_alpha(int((1.0 - self._brightness) * 255))
            dark.fill((0, 0, 0))
            surf.blit(dark, (0, 0))

        self._screen.blit(surf, (0, 0))
        pygame.display.flip()

    def set_brightness(self, value: float) -> None:
        self._brightness = max(0.0, min(1.0, value))

    def close(self) -> None:
        if _PYGAME_AVAILABLE:
            pygame.quit()
