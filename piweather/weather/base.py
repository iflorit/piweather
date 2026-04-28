from abc import ABC, abstractmethod
from dataclasses import dataclass


class WeatherFetchError(Exception):
    pass


@dataclass
class Current:
    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    weather_code: int
    is_day: bool


@dataclass
class HourlyPoint:
    hour: int
    temperature: float
    weather_code: int


@dataclass
class DailyPoint:
    temp_max: float
    temp_min: float
    weather_code: int


@dataclass
class WeatherData:
    current: Current
    hourly: list[HourlyPoint]
    today: DailyPoint


class WeatherProvider(ABC):
    @abstractmethod
    def fetch(self, lat: float, lon: float, units: str) -> WeatherData: ...
