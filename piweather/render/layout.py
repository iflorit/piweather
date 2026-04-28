from PIL import Image, ImageDraw

from piweather.render.themes import Theme
from piweather.render.views import (
    render_current,
    render_details,
    render_error,
    render_footer,
    render_header,
    render_hourly,
)
from piweather.state import AppState
from piweather.weather.base import WeatherData


def compose(
    state: AppState,
    weather: WeatherData | None,
    theme: Theme,
    size: tuple[int, int] = (240, 240),
    location_name: str = "",
) -> Image.Image:
    image = Image.new("RGB", size, theme.bg)
    draw = ImageDraw.Draw(image)

    render_header(image, draw, location_name, theme)

    if weather is None:
        render_error(image, draw, theme, "No weather data")
    else:
        view = state.view
        if view == "current":
            render_current(image, draw, weather, state, theme)
        elif view == "hourly":
            render_hourly(image, draw, weather, state, theme)
        elif view == "details":
            render_details(image, draw, weather, state, theme)
        else:
            render_error(image, draw, theme, f"Unknown view: {view}")

    render_footer(image, draw, state, theme)

    return image
