#!/bin/bash
# Setup script for Hebrew Clock on Jetson Orin Nano + Waveshare e-Paper Driver HAT
# Run: sudo bash setup.sh

set -e

echo "=== Hebrew Clock - Jetson Orin Nano Setup ==="

# --- 1. Enable SPI on the 40-pin header ---
echo ""
echo "[1/4] Checking SPI..."
if [ -e /dev/spidev0.0 ]; then
    echo "  SPI already enabled (/dev/spidev0.0 found)"
else
    echo "  SPI not enabled. Running jetson-io to configure the 40-pin header."
    echo "  In the tool that opens, select:"
    echo "    Configure Jetson 40pin Header -> Configure header pins manually -> Enable spi1"
    echo "  Then save, reboot, and re-run this script."
    echo ""
    read -p "  Open jetson-io now? [y/N] " answer
    if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
        python3 /opt/nvidia/jetson-io/jetson-io.py
    fi
    echo "  After enabling SPI and rebooting, re-run this script."
    exit 0
fi

# --- 2. Install system packages ---
echo ""
echo "[2/4] Installing system packages..."
apt-get update -qq
apt-get install -y -qq python3-pip python3-pil python3-spidev

# --- 3. Install Python dependencies ---
echo ""
echo "[3/4] Installing Python dependencies..."
pip3 install --break-system-packages Pillow python-bidi arabic-reshaper spidev Jetson.GPIO 2>/dev/null || \
pip3 install Pillow python-bidi arabic-reshaper spidev Jetson.GPIO

# --- 4. Set GPIO permissions ---
echo ""
echo "[4/4] Setting up GPIO permissions..."
# Add current user to gpio group if not already a member
if ! groups "$SUDO_USER" 2>/dev/null | grep -q gpio; then
    usermod -aG gpio "$SUDO_USER" 2>/dev/null && \
        echo "  Added $SUDO_USER to gpio group (log out and back in to take effect)" || \
        echo "  Could not add user to gpio group (may already be configured)"
else
    echo "  User already in gpio group"
fi

# Ensure SPI device is accessible
chmod 666 /dev/spidev0.0 2>/dev/null || true

echo ""
echo "=== Setup complete! ==="
echo ""
echo "Hardware connection:"
echo "  Plug the Waveshare e-Paper Driver HAT directly onto the Jetson Orin Nano 40-pin header."
echo "  Connect the e-paper flat cable from the HINK-E075A07-A0 screen to the HAT's 24-pin connector."
echo ""
echo "Test with:"
echo "  python3 main.py --mock --test    # renders to PNG (no hardware needed)"
echo "  python3 main.py --test           # single update on real display"
echo "  python3 main.py                  # continuous clock"
