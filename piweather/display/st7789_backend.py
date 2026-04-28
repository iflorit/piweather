"""ST7789 display driver using spidev + gpiozero directly.

No dependency on the st7789 pip package (which fails to build on ARMv6/Python 3.13).
Implements the minimal ST7789 init + pixel-write protocol over SPI.
"""

import struct
import time

from piweather.display.base import Display

try:
    import spidev as _spidev

    _SPIDEV_AVAILABLE = True
except ImportError:
    _spidev = None  # type: ignore[assignment]
    _SPIDEV_AVAILABLE = False

try:
    from gpiozero import PWMLED as _PWMLED
    from gpiozero import DigitalOutputDevice as _DigitalOut

    _GPIOZERO_AVAILABLE = True
except ImportError:
    _DigitalOut = None  # type: ignore[assignment]
    _PWMLED = None  # type: ignore[assignment]
    _GPIOZERO_AVAILABLE = False

# BCM pin assignments — Waveshare 1.3" IPS LCD HAT
_DC_PIN = 25
_RST_PIN = 27
_BL_PIN = 24
_SPI_BUS = 0
_SPI_DEV = 0
_SPI_HZ = 40_000_000  # 40 MHz — safe for Pi Zero W

# ST7789 commands
_SWRESET = 0x01
_SLPOUT = 0x11
_COLMOD = 0x3A
_MADCTL = 0x36
_CASET = 0x2A
_RASET = 0x2B
_RAMWR = 0x2C
_DISPON = 0x29
_INVON = 0x21


class St7789Display(Display):
    def __init__(self) -> None:
        if not _SPIDEV_AVAILABLE:
            raise RuntimeError(
                "spidev not available. Install: sudo apt-get install python3-spidev"
            )
        if not _GPIOZERO_AVAILABLE:
            raise RuntimeError(
                "gpiozero not available. Install: sudo apt-get install python3-gpiozero"
            )

        self._dc = _DigitalOut(_DC_PIN, active_high=True, initial_value=False)
        self._rst = _DigitalOut(_RST_PIN, active_high=True, initial_value=True)
        self._bl = _PWMLED(_BL_PIN)
        self._bl.value = 1.0

        self._spi = _spidev.SpiDev()
        self._spi.open(_SPI_BUS, _SPI_DEV)
        self._spi.max_speed_hz = _SPI_HZ
        self._spi.mode = 0b11  # CPOL=1, CPHA=1

        self._reset()
        self._init_sequence()

    # ------------------------------------------------------------------
    def _reset(self) -> None:
        self._rst.on()
        time.sleep(0.01)
        self._rst.off()
        time.sleep(0.01)
        self._rst.on()
        time.sleep(0.12)

    def _cmd(self, cmd: int) -> None:
        self._dc.off()
        self._spi.writebytes([cmd])

    def _data(self, data: bytes | list[int]) -> None:
        self._dc.on()
        if isinstance(data, bytes):
            # writebytes2 accepts bytes and is faster for large payloads
            self._spi.writebytes2(data)
        else:
            self._spi.writebytes(data)

    def _init_sequence(self) -> None:
        self._cmd(_SWRESET)
        time.sleep(0.15)
        self._cmd(_SLPOUT)
        time.sleep(0.05)
        self._cmd(_COLMOD)
        self._data([0x05])  # 16-bit RGB565
        self._cmd(_MADCTL)
        self._data([0x00])  # normal orientation
        self._cmd(_INVON)  # Waveshare HAT needs inversion
        time.sleep(0.01)
        self._cmd(_DISPON)
        time.sleep(0.05)

    # ------------------------------------------------------------------
    def show(self, image) -> None:
        rgb = image.convert("RGB").resize((240, 240))
        # Convert RGB888 → RGB565 packed big-endian
        pixels = rgb.tobytes()
        buf = bytearray(240 * 240 * 2)
        idx = 0
        for i in range(0, len(pixels), 3):
            r, g, b = pixels[i], pixels[i + 1], pixels[i + 2]
            rgb565 = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            struct.pack_into(">H", buf, idx, rgb565)
            idx += 2

        # Set column + row address to full 240×240
        self._cmd(_CASET)
        self._data([0x00, 0x00, 0x00, 0xEF])  # 0..239
        self._cmd(_RASET)
        self._data([0x00, 0x00, 0x00, 0xEF])
        self._cmd(_RAMWR)
        self._data(bytes(buf))

    def set_brightness(self, value: float) -> None:
        self._bl.value = max(0.0, min(1.0, value))

    def close(self) -> None:
        if hasattr(self, "_bl"):
            self._bl.value = 0.0
            self._bl.close()
        if hasattr(self, "_spi"):
            self._spi.close()
        if hasattr(self, "_dc"):
            self._dc.close()
        if hasattr(self, "_rst"):
            self._rst.close()
