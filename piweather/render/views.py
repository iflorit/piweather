from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from piweather.render.icons import get_icon
from piweather.render.themes import Theme
from piweather.state import AppState
from piweather.weather.base import WeatherData


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.load_default(size=size)


def render_header(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    location_name: str,
    theme: Theme,
) -> None:
    now_str = datetime.now().strftime("%H:%M")
    draw.rectangle([0, 0, image.width, 28], fill=theme.accent)
    draw.text(
        (image.width // 2, 14), now_str, fill=theme.bg, font=_font(16), anchor="mm"
    )
    loc_font = _font(11)
    draw.text(
        (image.width - 4, 14),
        location_name,
        fill=theme.bg,
        font=loc_font,
        anchor="rm",
    )


def render_footer(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    state: AppState,
    theme: Theme,
) -> None:
    y0 = 176
    draw.rectangle([0, y0, image.width, image.height], fill=theme.bg)
    dot_color = theme.ok if state.last_api_ok else theme.error
    draw.ellipse([6, y0 + 8, 18, y0 + 20], fill=dot_color)

    status_text = "API OK" if state.last_api_ok else "API ERR"
    draw.text(
        (24, y0 + 14), status_text, fill=theme.secondary, font=_font(11), anchor="lm"
    )

    unit_label = "°C" if state.units == "metric" else "°F"
    draw.text(
        (image.width - 4, y0 + 14),
        unit_label,
        fill=theme.secondary,
        font=_font(11),
        anchor="rm",
    )


def render_current(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    weather: WeatherData,
    state: AppState,
    theme: Theme,
) -> None:
    c = weather.current
    icon = get_icon(c.weather_code, c.is_day, 80, theme)
    image.paste(icon, (10, 40), icon)

    unit_sym = "°C" if state.units == "metric" else "°F"
    speed_unit = "km/h" if state.units == "metric" else "mph"

    temp_str = f"{c.temperature:.0f}{unit_sym}"
    draw.text((100, 55), temp_str, fill=theme.fg, font=_font(48), anchor="lt")

    row_y = 112
    draw.text(
        (100, row_y),
        f"Feels {c.feels_like:.0f}{unit_sym}",
        fill=theme.secondary,
        font=_font(13),
        anchor="lt",
    )
    row_y += 17
    draw.text(
        (100, row_y),
        f"Hum {c.humidity}%",
        fill=theme.secondary,
        font=_font(13),
        anchor="lt",
    )
    row_y += 17
    draw.text(
        (100, row_y),
        f"Wind {c.wind_speed:.0f} {speed_unit}",
        fill=theme.secondary,
        font=_font(13),
        anchor="lt",
    )

    # Max/Min
    draw.text(
        (10, 158),
        f"↑{weather.today.temp_max:.0f}  ↓{weather.today.temp_min:.0f}{unit_sym}",
        fill=theme.accent,
        font=_font(14),
        anchor="lt",
    )


def render_hourly(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    weather: WeatherData,
    state: AppState,
    theme: Theme,
) -> None:
    unit_sym = "°C" if state.units == "metric" else "°F"
    points = weather.hourly[:8]
    col_w = image.width // max(len(points), 1)
    y0 = 32

    for i, pt in enumerate(points):
        x = i * col_w + col_w // 2

        draw.text(
            (x, y0 + 4),
            f"{pt.hour:02d}h",
            fill=theme.secondary,
            font=_font(11),
            anchor="mt",
        )

        icon = get_icon(pt.weather_code, True, 24, theme)
        icon_x = x - 12
        icon_y = y0 + 18
        image.paste(icon, (icon_x, icon_y), icon)

        draw.text(
            (x, y0 + 48),
            f"{pt.temperature:.0f}{unit_sym}",
            fill=theme.fg,
            font=_font(12),
            anchor="mt",
        )

    # Separator line
    draw.line(
        [0, y0 + 65, image.width, y0 + 65],
        fill=theme.secondary,
        width=1,
    )


def render_details(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    weather: WeatherData,
    state: AppState,
    theme: Theme,
) -> None:
    c = weather.current
    unit_sym = "°C" if state.units == "metric" else "°F"
    speed_unit = "km/h" if state.units == "metric" else "mph"

    rows = [
        ("Temperature", f"{c.temperature:.1f} {unit_sym}"),
        ("Feels like", f"{c.feels_like:.1f} {unit_sym}"),
        ("Humidity", f"{c.humidity} %"),
        ("Wind", f"{c.wind_speed:.1f} {speed_unit}"),
        ("Weather code", str(c.weather_code)),
        (
            "Max / Min",
            f"{weather.today.temp_max:.0f} / {weather.today.temp_min:.0f} {unit_sym}",
        ),
    ]

    y = 35
    for label, value in rows:
        draw.text((10, y), label, fill=theme.secondary, font=_font(12), anchor="lt")
        draw.text(
            (image.width - 8, y), value, fill=theme.fg, font=_font(12), anchor="rt"
        )
        y += 22
        draw.line([8, y - 2, image.width - 8, y - 2], fill=theme.bg, width=1)


def render_error(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    theme: Theme,
    message: str = "No data",
) -> None:
    draw.rectangle([0, 29, image.width, 175], fill=theme.error)
    draw.text(
        (image.width // 2, 100),
        message,
        fill=(255, 255, 255),
        font=_font(16),
        anchor="mm",
    )
