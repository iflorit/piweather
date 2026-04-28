from piweather.state import AppState


def test_next_view_cycles():
    state = AppState(view="current")
    state.next_view()
    assert state.view == "hourly"
    state.next_view()
    assert state.view == "details"
    state.next_view()
    assert state.view == "current"


def test_toggle_units():
    state = AppState(units="metric")
    state.toggle_units()
    assert state.units == "imperial"
    state.toggle_units()
    assert state.units == "metric"


def test_next_location_wraps():
    state = AppState(location_index=0)
    state.next_location(max_idx=1)
    assert state.location_index == 1
    state.next_location(max_idx=1)
    assert state.location_index == 0
