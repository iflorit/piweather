import pytest

from piweather.weather.base import Current, DailyPoint, HourlyPoint, WeatherData


@pytest.fixture
def sample_weather_data() -> WeatherData:
    return WeatherData(
        current=Current(
            temperature=22.5,
            feels_like=21.0,
            humidity=60,
            wind_speed=15.0,
            weather_code=0,
            is_day=True,
        ),
        hourly=[
            HourlyPoint(hour=h, temperature=20.0 + h * 0.5, weather_code=0)
            for h in range(8)
        ],
        today=DailyPoint(temp_max=26.0, temp_min=16.0, weather_code=0),
    )


@pytest.fixture
def open_meteo_response() -> dict:
    # Minimal real-shaped response from Open-Meteo API
    hourly_times = [f"2024-01-15T{h:02d}:00" for h in range(24)]
    hourly_times += [f"2024-01-16T{h:02d}:00" for h in range(24)]

    return {
        "_ts": 0,
        "latitude": 41.39,
        "longitude": 2.16,
        "timezone": "Europe/Madrid",
        "current": {
            "time": "2024-01-15T14:00",
            "temperature_2m": 22.5,
            "apparent_temperature": 21.0,
            "relative_humidity_2m": 60,
            "wind_speed_10m": 15.0,
            "weather_code": 0,
            "is_day": 1,
        },
        "hourly": {
            "time": hourly_times,
            "temperature_2m": [18.0 + i * 0.2 for i in range(48)],
            "weather_code": [0] * 48,
        },
        "daily": {
            "time": ["2024-01-15", "2024-01-16"],
            "temperature_2m_max": [26.0, 25.0],
            "temperature_2m_min": [16.0, 15.0],
            "weather_code": [0, 1],
        },
    }
