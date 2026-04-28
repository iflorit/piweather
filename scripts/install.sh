#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CONFIG_DIR="$HOME/.config/piweather"
BOOT_CONFIG="/boot/firmware/config.txt"

echo "==> Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip libopenjp2-7

echo "==> Enabling SPI..."
if ! grep -q "^dtparam=spi=on" "$BOOT_CONFIG" 2>/dev/null; then
    echo "dtparam=spi=on" | sudo tee -a "$BOOT_CONFIG"
    echo "    SPI line added to $BOOT_CONFIG"
else
    echo "    SPI already enabled."
fi

echo "==> Creating virtual environment..."
cd "$PROJECT_DIR"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e '.[pi]'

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
echo "Reboot required for SPI to take effect. Then: sudo systemctl start piweather"
