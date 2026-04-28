from dataclasses import dataclass


@dataclass
class Theme:
    bg: tuple[int, int, int]
    fg: tuple[int, int, int]
    accent: tuple[int, int, int]
    secondary: tuple[int, int, int]
    ok: tuple[int, int, int]
    error: tuple[int, int, int]


LIGHT = Theme(
    bg=(245, 245, 240),
    fg=(30, 30, 30),
    accent=(30, 120, 200),
    secondary=(100, 100, 100),
    ok=(50, 160, 50),
    error=(200, 50, 50),
)

DARK = Theme(
    bg=(15, 15, 20),
    fg=(230, 230, 230),
    accent=(80, 160, 255),
    secondary=(140, 140, 140),
    ok=(80, 200, 80),
    error=(230, 80, 80),
)


def resolve(theme_name: str, is_day: bool) -> Theme:
    if theme_name == "light":
        return LIGHT
    if theme_name == "dark":
        return DARK
    return LIGHT if is_day else DARK
