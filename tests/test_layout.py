from piweather.render.layout import compose
from piweather.render.themes import LIGHT
from piweather.state import AppState


def test_compose_current_returns_correct_size(sample_weather_data):
    state = AppState(view="current")
    theme = LIGHT
    image = compose(state, sample_weather_data, theme)
    assert image.size == (240, 240)


def test_compose_no_weather_returns_error_view():
    state = AppState(view="current")
    theme = LIGHT
    image = compose(state, None, theme)
    assert image.size == (240, 240)


def test_compose_all_views(sample_weather_data):
    theme = LIGHT
    for view in ("current", "hourly", "details"):
        state = AppState(view=view)
        image = compose(state, sample_weather_data, theme)
        assert image.size == (240, 240), f"Failed for view={view}"
