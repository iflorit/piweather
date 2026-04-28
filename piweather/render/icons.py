from PIL import Image, ImageDraw

from piweather.render.themes import Theme


def _clear_day(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    color = (255, 210, 50)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    # rays
    import math

    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x1 = cx + int((r + 3) * math.cos(rad))
        y1 = cy + int((r + 3) * math.sin(rad))
        x2 = cx + int((r + 8) * math.cos(rad))
        y2 = cy + int((r + 8) * math.sin(rad))
        draw.line([x1, y1, x2, y2], fill=color, width=2)


def _clear_night(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    # crescent: full circle minus offset circle
    color = (220, 220, 180)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    offset = int(r * 0.45)
    draw.ellipse(
        [cx - r + offset, cy - r - 2, cx + r + offset, cy + r - 2],
        fill=(0, 0, 0, 0),
    )


def _cloud(
    draw: ImageDraw.ImageDraw, cx: int, cy: int, w: int, h: int, color: tuple
) -> None:
    # Three overlapping ellipses for a cloud shape
    r_small = h // 2
    r_big = int(h * 0.6)
    draw.ellipse([cx - r_big, cy - r_big, cx + r_big, cy + r_big], fill=color)
    draw.ellipse(
        [cx - w // 2, cy - r_small, cx - w // 2 + h, cy - r_small + h],
        fill=color,
    )
    draw.ellipse(
        [
            cx + w // 4 - h // 2,
            cy - r_small - 4,
            cx + w // 4 + h // 2,
            cy - r_small + h - 4,
        ],
        fill=color,
    )
    draw.rectangle(
        [cx - w // 2, cy, cx + w // 2, cy + r_small],
        fill=color,
    )


def get_icon(weather_code: int, is_day: bool, size: int, theme: Theme) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = size // 2
    cy = size // 2
    r = size // 2 - 4
    cloud_color = (180, 180, 190)

    if weather_code == 0:
        # clear
        if is_day:
            _clear_day(draw, cx, cy, r - 4)
        else:
            _clear_night(draw, cx, cy, r - 4)

    elif weather_code in (1, 2, 3):
        # partly cloudy / overcast
        if is_day:
            sun_r = size // 4
            _clear_day(draw, cx - size // 6, cy - size // 6, sun_r)
        else:
            moon_r = size // 4
            _clear_night(draw, cx - size // 6, cy - size // 6, moon_r)
        _cloud(draw, cx + size // 8, cy + size // 8, size // 2, size // 4, cloud_color)

    elif weather_code in (45, 48):
        # fog
        for i in range(4):
            y = cy - size // 4 + i * (size // 6)
            alpha = 160 - i * 20
            draw.line(
                [cx - size // 3, y, cx + size // 3, y],
                fill=(200, 200, 200, alpha),
                width=3,
            )

    elif 51 <= weather_code <= 67:
        # drizzle / rain
        _cloud(draw, cx, cy - size // 6, size // 2, size // 4, cloud_color)
        rain_color = (80, 140, 220)
        for i in range(4):
            x = cx - size // 4 + i * (size // 5)
            y0 = cy + size // 8
            draw.line([x, y0, x - 3, y0 + size // 6], fill=rain_color, width=2)

    elif 71 <= weather_code <= 77:
        # snow
        _cloud(draw, cx, cy - size // 6, size // 2, size // 4, cloud_color)
        snow_color = (230, 240, 255)
        for i in range(4):
            x = cx - size // 4 + i * (size // 5)
            y = cy + size // 5
            r_flake = max(2, size // 16)
            draw.ellipse(
                [x - r_flake, y - r_flake, x + r_flake, y + r_flake],
                fill=snow_color,
            )

    elif 80 <= weather_code <= 82:
        # showers
        _cloud(draw, cx, cy - size // 6, size // 2, size // 4, cloud_color)
        rain_color = (60, 120, 210)
        drop_size = max(3, size // 14)
        for i in range(3):
            x = cx - size // 5 + i * (size // 5)
            y = cy + size // 8 + (i % 2) * 5
            draw.ellipse(
                [x - drop_size // 2, y, x + drop_size // 2, y + drop_size],
                fill=rain_color,
            )

    elif 95 <= weather_code <= 99:
        # thunderstorm
        _cloud(draw, cx, cy - size // 6, size // 2, size // 4, cloud_color)
        bolt = [
            (cx + 2, cy + size // 8),
            (cx - size // 8, cy + size // 4),
            (cx, cy + size // 4),
            (cx - size // 6, cy + size // 2),
            (cx + size // 8, cy + size // 4 + 2),
            (cx, cy + size // 4 + 2),
            (cx + 2, cy + size // 8),
        ]
        draw.polygon(bolt, fill=(255, 220, 0))

    else:
        # fallback: question mark drawn manually
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=theme.secondary,
            width=2,
        )
        # top arc of ?
        arc_r = r // 2
        draw.arc(
            [cx - arc_r, cy - r + 4, cx + arc_r, cy - r + 4 + arc_r * 2],
            start=200,
            end=340,
            fill=theme.fg,
            width=2,
        )
        # stem
        draw.line([cx, cy - r + 4 + arc_r, cx, cy + 2], fill=theme.fg, width=2)
        # dot
        draw.ellipse([cx - 2, cy + 6, cx + 2, cy + 10], fill=theme.fg)

    return img
