# piweather

Full-colour weather station for Raspberry Pi Zero W with the Waveshare 1.3" IPS LCD HAT (240×240, ST7789 driver). Fetches data from [Open-Meteo](https://open-meteo.com/) — no API key required.

<!-- screenshot here -->

---

## Hardware required

| Component | Notes |
|-----------|-------|
| Raspberry Pi Zero W | or Zero 2 W |
| [Waveshare 1.3" IPS LCD HAT](https://www.amazon.es/dp/B07FJQ4F2C) | 240×240, ST7789, SPI |
| microSD card 8 GB+ | Class 10 recommended |
| 5 V / 2 A USB power supply | |

---

## Wiring (BCM pin numbers)

| Signal | BCM | Physical | HAT label |
|--------|-----|----------|-----------|
| SPI MOSI | 10 | 19 | MOSI |
| SPI SCLK | 11 | 23 | SCLK |
| SPI CS0 | 8 | 24 | CS |
| DC | 25 | 22 | DC |
| RST | 27 | 13 | RST |
| Backlight | 24 | 18 | BL |
| Joystick UP | 6 | 31 | UP |
| Joystick DOWN | 19 | 35 | DOWN |
| Joystick LEFT | 5 | 29 | LEFT |
| Joystick RIGHT | 26 | 37 | RIGHT |
| Joystick PRESS | 13 | 33 | PRESS |
| KEY1 | 21 | 40 | KEY1 |
| KEY2 | 20 | 38 | KEY2 |
| KEY3 | 16 | 36 | KEY3 |

---

## Quick start (dev on macOS / Linux)

```bash
git clone https://github.com/youruser/piweather
cd piweather
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
python -m piweather --backend hdmi --config config.example.toml
```

A 480×480 pygame window opens. Use keyboard controls listed below.

---

## Install on Raspberry Pi

```bash
git clone https://github.com/youruser/piweather
cd piweather
chmod +x scripts/install.sh
./scripts/install.sh
sudo reboot
# After reboot:
sudo systemctl start piweather
```

---

## Configuration

Copy `config.example.toml` to `~/.config/piweather/config.toml` and edit it:

```toml
[[locations]]
name = "Barcelona"
latitude = 41.3888
longitude = 2.159

[settings]
units = "metric"        # "metric" | "imperial"
refresh_interval = 600  # seconds between API fetches
theme = "auto"          # "light" | "dark" | "auto" (follows is_day from API)
brightness = 0.8        # 0.0 – 1.0
```

Multiple `[[locations]]` blocks are supported; cycle through them with the joystick LEFT/RIGHT.

---

## Controls

### Keyboard (hdmi backend)

| Key | Action |
|-----|--------|
| ↑ | Next view |
| ↓ | Previous view |
| → | Next location |
| ← | Previous location |
| Space / Enter | Force refresh |
| 1 | Toggle units (°C / °F) |
| 2 | Cycle brightness |
| 3 | Cycle theme |
| Q / Esc | Quit |

### HAT buttons (st7789 backend)

| Control | Action |
|---------|--------|
| Joystick UP | Next view |
| Joystick DOWN | Previous view |
| Joystick LEFT | Previous location |
| Joystick RIGHT | Next location |
| Joystick PRESS | Force refresh |
| KEY1 | Toggle units |
| KEY2 | Cycle brightness |
| KEY3 | Cycle theme |

---

## Views

| View | Description |
|------|-------------|
| **current** | Large temperature, weather icon, feels-like, humidity, wind, daily max/min |
| **hourly** | 8-hour strip with icon + temperature per hour |
| **details** | Full data table: temperature, feels-like, humidity, wind, WMO code, max/min |

---

## Troubleshooting

**SPI not enabled**
```
RuntimeError: st7789 package is not installed ...
```
Run `sudo raspi-config` → Interface Options → SPI → Enable, or check that `/dev/spidev0.0` exists.

**Display blank after boot**
Verify backlight wiring (BCM 24). Check `sudo systemctl status piweather` for errors.

**API timeout**
piweather will fall back to the last cached response (stored in `~/.cache/piweather/weather.json`). The status dot in the footer turns red. Check your network connection.

**Black screen on macOS**
Ensure `pygame` is installed (`pip install -e '.[dev]'`). On Apple Silicon you may need `pip install pygame==2.5.2`.

---

## License

MIT — see [LICENSE](LICENSE).
