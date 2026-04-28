import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Location:
    name: str
    latitude: float
    longitude: float


@dataclass
class Settings:
    units: str = "metric"
    refresh_interval: int = 600
    theme: str = "auto"
    brightness: float = 0.8


@dataclass
class Config:
    locations: list[Location]
    settings: Settings = field(default_factory=Settings)


def _default_config() -> Config:
    return Config(
        locations=[Location(name="Barcelona", latitude=41.3888, longitude=2.159)],
        settings=Settings(),
    )


def load(path: Path | None = None) -> Config:
    if path is None:
        path = Path.home() / ".config" / "piweather" / "config.toml"

    if not path.exists():
        return _default_config()

    data = tomllib.loads(path.read_text(encoding="utf-8"))

    locations = [
        Location(
            name=loc["name"],
            latitude=float(loc["latitude"]),
            longitude=float(loc["longitude"]),
        )
        for loc in data.get("locations", [])
    ]

    if not locations:
        locations = [Location(name="Barcelona", latitude=41.3888, longitude=2.159)]

    raw = data.get("settings", {})
    settings = Settings(
        units=raw.get("units", "metric"),
        refresh_interval=int(raw.get("refresh_interval", 600)),
        theme=raw.get("theme", "auto"),
        brightness=float(raw.get("brightness", 0.8)),
    )

    return Config(locations=locations, settings=settings)
