from piweather.display.base import Display

try:
    import st7789 as _st7789_lib

    _ST7789_AVAILABLE = True
except ImportError:
    _st7789_lib = None  # type: ignore[assignment]
    _ST7789_AVAILABLE = False

try:
    from gpiozero import PWMLED as _PWMLED

    _GPIOZERO_AVAILABLE = True
except ImportError:
    _PWMLED = None  # type: ignore[assignment]
    _GPIOZERO_AVAILABLE = False


# BCM pin assignments for Waveshare 1.3" HAT
_DC = 25
_RST = 27
_BL = 24
_CS = 0


class St7789Display(Display):
    def __init__(self) -> None:
        if not _ST7789_AVAILABLE:
            raise RuntimeError(
                "st7789 package is not installed. "
                "Install it with: pip install st7789  (Pi only)"
            )
        if not _GPIOZERO_AVAILABLE:
            raise RuntimeError(
                "gpiozero package is not installed. "
                "Install it with: pip install gpiozero  (Pi only)"
            )

        self._display = _st7789_lib.ST7789(
            port=0,
            cs=_CS,
            dc=_DC,
            rst=_RST,
            backlight=_BL,
            width=240,
            height=240,
            rotation=0,
            invert=True,
            spi_speed_hz=60 * 1000 * 1000,
        )
        self._backlight = _PWMLED(_BL)
        self._backlight.value = 1.0

    def show(self, image) -> None:
        rgb_image = image.convert("RGB")
        self._display.display(rgb_image)

    def set_brightness(self, value: float) -> None:
        v = max(0.0, min(1.0, value))
        self._backlight.value = v

    def close(self) -> None:
        if _GPIOZERO_AVAILABLE and hasattr(self, "_backlight"):
            self._backlight.value = 0
            self._backlight.close()
