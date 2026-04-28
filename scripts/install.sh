#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CONFIG_DIR="$HOME/.config/piweather"
BOOT_CONFIG="/boot/firmware/config.txt"

echo "==> Installing system dependencies..."
sudo apt-get update -qq
sudo apt-get install -y \
    python3 python3-venv python3-pip libopenjp2-7 \
    python3-pillow python3-requests python3-platformdirs \
    python3-gpiozero python3-spidev python3-lgpio

echo "==> Enabling SPI..."
# Handle both uncommented and missing lines; avoid matching commented-out lines.
if grep -q "^#dtparam=spi=on" "$BOOT_CONFIG" 2>/dev/null; then
    sudo sed -i 's/^#dtparam=spi=on/dtparam=spi=on/' "$BOOT_CONFIG"
    echo "    SPI uncommented in $BOOT_CONFIG"
elif ! grep -q "^dtparam=spi=on" "$BOOT_CONFIG" 2>/dev/null; then
    echo "dtparam=spi=on" | sudo tee -a "$BOOT_CONFIG" > /dev/null
    echo "    SPI line added to $BOOT_CONFIG"
else
    echo "    SPI already enabled."
fi

echo "==> Creating virtual environment..."
cd "$PROJECT_DIR"
python3 -m venv .venv

# Symlink system packages instead of compiling from source on ARMv6.
# pip install of packages with C extensions (Pillow, lgpio) is extremely slow
# on Pi Zero W and may fail. The system apt packages are already compiled.
SP=".venv/lib/python$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')/site-packages"

symlink_if_exists() {
    local src="$1" dst="$SP/$(basename "$1")"
    [ -e "$src" ] && ln -sf "$src" "$dst" && echo "    linked $(basename "$src")"
}

echo "==> Linking system packages into venv..."
for pkg in PIL requests platformdirs urllib3 certifi charset_normalizer idna \
           gpiozero colorzero lgpio.py RPi; do
    symlink_if_exists "/usr/lib/python3/dist-packages/$pkg"
done
# _lgpio C extension (needed by lgpio.py)
for f in /usr/lib/python3/dist-packages/_lgpio.cpython-*.so; do
    symlink_if_exists "$f"
done
# spidev C extension
for f in /usr/lib/python3/dist-packages/spidev.cpython-*.so; do
    symlink_if_exists "$f"
done

echo "==> Installing piweather package..."
.venv/bin/pip install -e '.' --no-deps --quiet

echo "==> Setting up configuration..."
mkdir -p "$CONFIG_DIR"
if [ ! -f "$CONFIG_DIR/config.toml" ]; then
    cp "$PROJECT_DIR/config.example.toml" "$CONFIG_DIR/config.toml"
    echo "    Config copied to $CONFIG_DIR/config.toml"
else
    echo "    Config already exists at $CONFIG_DIR/config.toml — not overwriting."
fi

echo "==> Installing systemd service..."
sudo cp "$PROJECT_DIR/systemd/piweather.service" /etc/systemd/system/piweather.service
sudo systemctl daemon-reload
sudo systemctl enable piweather.service

echo ""
echo "Installation complete."
if ! ls /dev/spidev* > /dev/null 2>&1; then
    echo "Reboot required for SPI to take effect. Then: sudo systemctl start piweather"
else
    echo "SPI already active. Run: sudo systemctl start piweather"
fi
