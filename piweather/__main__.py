import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="piweather — weather station display")
    parser.add_argument(
        "--backend",
        choices=["hdmi", "st7789"],
        default=None,
        help="Display backend (default: auto-detect)",
    )
    parser.add_argument("--config", type=Path, default=None)
    args = parser.parse_args()

    from piweather.config import load

    config = load(args.config)

    backend = args.backend
    if backend is None:
        backend = "st7789" if os.path.exists("/dev/spidev0.0") else "hdmi"

    if backend == "hdmi":
        from piweather.display.hdmi import HdmiDisplay
        from piweather.input.keyboard import KeyboardInput

        display = HdmiDisplay(scale=2)
        inp = KeyboardInput()
    else:
        from piweather.display.st7789_backend import St7789Display
        from piweather.input.gpio_input import GpioInput

        display = St7789Display()
        inp = GpioInput()

    from piweather.app import run
    from piweather.weather.open_meteo import OpenMeteoProvider

    try:
        run(config, display, inp, OpenMeteoProvider())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
