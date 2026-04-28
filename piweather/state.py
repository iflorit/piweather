from dataclasses import dataclass

VIEWS = ["current", "hourly", "details"]


@dataclass
class AppState:
    view: str = "current"
    location_index: int = 0
    units: str = "metric"
    theme: str = "auto"
    brightness: float = 0.8
    dirty: bool = True
    last_api_ok: bool = True

    def next_view(self) -> None:
        idx = VIEWS.index(self.view)
        self.view = VIEWS[(idx + 1) % len(VIEWS)]
        self.dirty = True

    def prev_view(self) -> None:
        idx = VIEWS.index(self.view)
        self.view = VIEWS[(idx - 1) % len(VIEWS)]
        self.dirty = True

    def next_location(self, max_idx: int) -> None:
        self.location_index = (self.location_index + 1) % (max_idx + 1)
        self.dirty = True

    def prev_location(self) -> None:
        # caller must pass max_idx if wrapping needed; simple decrement with floor at 0
        if self.location_index > 0:
            self.location_index -= 1
        self.dirty = True

    def toggle_units(self) -> None:
        self.units = "imperial" if self.units == "metric" else "metric"
        self.dirty = True

    def toggle_theme(self) -> None:
        order = ["auto", "light", "dark"]
        idx = order.index(self.theme)
        self.theme = order[(idx + 1) % len(order)]
        self.dirty = True

    def set_brightness(self, v: float) -> None:
        self.brightness = max(0.0, min(1.0, v))
        self.dirty = True
