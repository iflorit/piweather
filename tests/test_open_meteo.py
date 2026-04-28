import json
import time
from unittest.mock import MagicMock, patch

import pytest

from piweather.weather.base import WeatherData
from piweather.weather.open_meteo import OpenMeteoProvider


@pytest.fixture(autouse=True)
def clean_cache(tmp_path, monkeypatch):
    """Redirect cache to a temp directory for each test."""
    cache_file = tmp_path / "weather.json"

    def _fake_cache_path():
        return cache_file

    monkeypatch.setattr("piweather.weather.open_meteo._cache_path", _fake_cache_path)
    yield cache_file


def _make_response(open_meteo_response):
    mock_resp = MagicMock()
    mock_resp.json.return_value = open_meteo_response
    mock_resp.raise_for_status.return_value = None
    return mock_resp


def test_fetch_parses_response(open_meteo_response):
    with patch(
        "requests.get", return_value=_make_response(open_meteo_response)
    ) as mock_get:
        provider = OpenMeteoProvider()
        result = provider.fetch(41.39, 2.16, "metric", refresh_interval=600)

    assert isinstance(result, WeatherData)
    assert result.current.temperature == 22.5
    assert result.current.humidity == 60
    assert result.current.is_day is True
    assert result.today.temp_max == 26.0
    assert len(result.hourly) == 8
    mock_get.assert_called_once()


def test_fetch_uses_cache(open_meteo_response, clean_cache):
    # Pre-populate cache with a fresh timestamp
    payload = dict(open_meteo_response)
    payload["_ts"] = time.time()
    clean_cache.write_text(json.dumps(payload), encoding="utf-8")

    with patch("requests.get") as mock_get:
        provider = OpenMeteoProvider()
        result = provider.fetch(41.39, 2.16, "metric", refresh_interval=600)

    assert isinstance(result, WeatherData)
    mock_get.assert_not_called()


def test_fetch_falls_back_to_stale_cache_on_error(open_meteo_response, clean_cache):
    # Stale cache (old timestamp)
    payload = dict(open_meteo_response)
    payload["_ts"] = 0
    clean_cache.write_text(json.dumps(payload), encoding="utf-8")

    with patch("requests.get", side_effect=ConnectionError("network down")):
        provider = OpenMeteoProvider()
        result = provider.fetch(41.39, 2.16, "metric", refresh_interval=600)

    assert isinstance(result, WeatherData)
    assert result.current.temperature == 22.5
