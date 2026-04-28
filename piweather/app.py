import time

from piweather.config import Config
from piweather.display.base import Display
from piweather.input.base import Action, InputHandler
from piweather.render.layout import compose
from piweather.render.themes import resolve
from piweather.state import AppState
from piweather.weather.base import WeatherData, WeatherProvider


def run(
    config: Config,
    display: Display,
    input_handler: InputHandler,
    provider: WeatherProvider,
) -> None:
    state = AppState(
        units=config.settings.units,
        theme=config.settings.theme,
        brightness=config.settings.brightness,
    )

    weather: WeatherData | None = None
    last_fetch = 0.0
    locations = config.locations

    try:
        while True:
            actions = input_handler.poll()

            for action in actions:
                if action == Action.QUIT:
                    return
                elif action == Action.VIEW_NEXT:
                    state.next_view()
                elif action == Action.VIEW_PREV:
                    state.prev_view()
                elif action == Action.LOC_NEXT:
                    state.next_location(len(locations) - 1)
                elif action == Action.LOC_PREV:
                    state.prev_location()
                elif action == Action.REFRESH:
                    last_fetch = 0.0
                elif action == Action.TOGGLE_UNITS:
                    state.toggle_units()
                elif action == Action.TOGGLE_THEME:
                    state.toggle_theme()
                elif action == Action.TOGGLE_BRIGHTNESS:
                    # Cycle through 3 brightness levels
                    levels = [0.3, 0.6, 1.0]
                    current_idx = 0
                    for i, lvl in enumerate(levels):
                        if abs(state.brightness - lvl) < 0.15:
                            current_idx = i
                            break
                    next_brightness = levels[(current_idx + 1) % len(levels)]
                    state.set_brightness(next_brightness)
                    display.set_brightness(next_brightness)

            now = time.monotonic()
            if state.dirty or (now - last_fetch) > config.settings.refresh_interval:
                loc = locations[state.location_index]
                try:
                    weather = provider.fetch(
                        loc.latitude,
                        loc.longitude,
                        state.units,
                        config.settings.refresh_interval,
                    )
                    state.last_api_ok = True
                except Exception:
                    state.last_api_ok = False
                last_fetch = now

            is_day = weather.current.is_day if weather else True
            theme = resolve(state.theme, is_day)

            loc_name = locations[state.location_index].name if locations else ""
            image = compose(state, weather, theme, location_name=loc_name)

            display.show(image)
            state.dirty = False

            time.sleep(0.05)
    finally:
        display.close()
        input_handler.close()
