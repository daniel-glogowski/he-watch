"""Configuration for Hebrew Clock E-Ink Display on Jetson Nano."""

# Display specifications
DISPLAY_WIDTH = 880
DISPLAY_HEIGHT = 528

# Jetson Nano GPIO pin assignments (BCM numbering)
# Using physical pin numbers from 40-pin header
PIN_DC = 25      # Pin 22 - Data/Command
PIN_RST = 24     # Pin 18 - Reset
PIN_BUSY = 23    # Pin 16 - Busy
PIN_CS = 8       # SPI1_CS0 (Pin 24)

# SPI configuration
SPI_BUS = 0
SPI_DEVICE = 0
SPI_SPEED_HZ = 4000000  # 4MHz

# Font settings
FONT_PATH = "fonts/NotoSerifHebrew-Regular.ttf"
FONT_SIZE = 80  # Starting size, will be adjusted based on text length

# Refresh settings
REFRESH_CHECK_INTERVAL = 1  # Check every 1 second
# Display only updates when minute changes (max 1 refresh per minute)

# E-ink display timing (milliseconds)
RESET_DELAY_MS = 10
BUSY_TIMEOUT_MS = 30000  # 30 seconds max wait for busy
