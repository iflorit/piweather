import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

from piweather.weather.base import (
    Current,
    DailyPoint,
    HourlyPoint,
    WeatherData,
    WeatherFetchError,
    WeatherProvider,
)

try:
    from platformdirs import user_cache_dir as _pf_cache_dir

    def _cache_dir() -> Path:
        return Path(_pf_cache_dir("piweather"))

except ImportError:

    def _cache_dir() -> Path:  # type: ignore[misc]
        return Path.home() / ".cache" / "piweather"


API_URL = "https://api.open-meteo.com/v1/forecast"
_CACHE_FILE = "weather.json"


def _cache_path() -> Path:
    d = _cache_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / _CACHE_FILE


def _load_cache() -> dict | None:
    p = _cache_path()
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def _save_cache(payload: dict) -> None:
    try:
        _cache_path().write_text(json.dumps(payload), encoding="utf-8")
    except Exception:
        pass


def _parse(raw: dict) -> WeatherData:
    c = raw["current"]
    current = Current(
        temperature=float(c["temperature_2m"]),
        feels_like=float(c["apparent_temperature"]),
        humidity=int(c["relative_humidity_2m"]),
        wind_speed=float(c["wind_speed_10m"]),
        weather_code=int(c["weather_code"]),
        is_day=bool(c["is_day"]),
    )

    # Find index of the hour closest to current time in the hourly array.
    current_time_str: str = c["time"]  # e.g. "2024-01-15T14:00"
    try:
        current_dt = datetime.fromisoformat(current_time_str)
        hourly_times: list[str] = raw["hourly"]["time"]
        start_idx = 0
        for i, t in enumerate(hourly_times):
            if datetime.fromisoformat(t) >= current_dt:
                start_idx = i
                break
    except Exception:
        start_idx = 0

    hourly_temps: list[float] = raw["hourly"]["temperature_2m"]
    hourly_codes: list[int] = raw["hourly"]["weather_code"]
    hourly_times_list: list[str] = raw["hourly"]["time"]

    hourly: list[HourlyPoint] = []
    for i in range(start_idx, min(start_idx + 8, len(hourly_temps))):
        try:
            hour = datetime.fromisoformat(hourly_times_list[i]).hour
        except Exception:
            hour = i % 24
        hourly.append(
            HourlyPoint(
                hour=hour,
                temperature=float(hourly_temps[i]),
                weather_code=int(hourly_codes[i]),
            )
        )

    d = raw["daily"]
    today = DailyPoint(
        temp_max=float(d["temperature_2m_max"][0]),
        temp_min=float(d["temperature_2m_min"][0]),
        weather_code=int(d["weather_code"][0]),
    )

    return WeatherData(current=current, hourly=hourly, today=today)


class OpenMeteoProvider(WeatherProvider):
    def fetch(
        self, lat: float, lon: float, units: str, refresh_interval: int = 600
    ) -> WeatherData:
        cache = _load_cache()
        now = time.time()

        if cache is not None:
            age = now - cache.get("_ts", 0)
            if age < refresh_interval:
                return _parse(cache)

        wind_unit = "mph" if units == "imperial" else "kmh"
        temp_unit = "fahrenheit" if units == "imperial" else "celsius"

        params = {
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,apparent_temperature,"
                "relative_humidity_2m,wind_speed_10m,weather_code,is_day"
            ),
            "hourly": "temperature_2m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "timezone": "auto",
            "forecast_days": 2,
            "wind_speed_unit": wind_unit,
            "temperature_unit": temp_unit,
        }

        try:
            resp = requests.get(API_URL, params=params, timeout=10)
            resp.raise_for_status()
            payload = resp.json()
            payload["_ts"] = now
            _save_cache(payload)
            return _parse(payload)
        except Exception as exc:
            if cache is not None:
                print(
                    f"piweather: API error ({exc}), using stale cache", file=sys.stderr
                )
                return _parse(cache)
            raise WeatherFetchError(f"Failed to fetch weather data: {exc}") from exc
