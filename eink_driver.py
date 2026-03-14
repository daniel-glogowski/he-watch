"""SSD1677 E-Ink Display Driver for Jetson Orin Nano.

Supports HINK-E075A07-A0 (880x528, Black/White/Red, using B/W only).
Designed for use with Waveshare e-Paper Driver HAT.
"""

import time
import config


class EinkDisplay:
    """SSD1677 e-ink display driver."""

    # SSD1677 Commands
    PANEL_SETTING = 0x00
    POWER_SETTING = 0x01
    POWER_OFF = 0x02
    POWER_ON = 0x04
    BOOSTER_SOFT_START = 0x06
    DEEP_SLEEP = 0x07
    DATA_START_TRANSMISSION_1 = 0x10
    DATA_STOP = 0x11
    DISPLAY_REFRESH = 0x12
    DATA_START_TRANSMISSION_2 = 0x13
    VCOM_AND_DATA_INTERVAL_SETTING = 0x50
    TCON_SETTING = 0x60
    RESOLUTION_SETTING = 0x61
    GATE_SOURCE_START_SETTING = 0x65
    GET_STATUS = 0x71
    AUTO_MEASURE_VCOM = 0x80
    VCOM_VALUE = 0x81
    VCM_DC_SETTING = 0x82

    def __init__(self):
        """Initialize the display driver."""
        self.width = config.DISPLAY_WIDTH
        self.height = config.DISPLAY_HEIGHT
        self.spi = None
        self.GPIO = None

    def init(self):
        """Initialize GPIO and SPI, then initialize the display."""
        # Lazy import hardware libraries
        import spidev
        try:
            import Jetson.GPIO as GPIO
        except ImportError:
            import RPi.GPIO as GPIO
        self.GPIO = GPIO

        # GPIO setup
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(config.PIN_RST, GPIO.OUT)
        GPIO.setup(config.PIN_DC, GPIO.OUT)
        GPIO.setup(config.PIN_CS, GPIO.OUT)
        GPIO.setup(config.PIN_BUSY, GPIO.IN)

        # SPI setup
        self.spi = spidev.SpiDev()
        self.spi.open(config.SPI_BUS, config.SPI_DEVICE)
        self.spi.max_speed_hz = config.SPI_SPEED_HZ
        self.spi.mode = 0b00

        # Hardware reset
        self._reset()

        # Wait for display ready
        self._wait_until_idle()

        # Initialize display registers
        self._init_display()

    def _reset(self):
        """Hardware reset the display."""
        self.GPIO.output(config.PIN_RST, self.GPIO.HIGH)
        time.sleep(0.02)
        self.GPIO.output(config.PIN_RST, self.GPIO.LOW)
        time.sleep(0.002)
        self.GPIO.output(config.PIN_RST, self.GPIO.HIGH)
        time.sleep(0.02)

    def _wait_until_idle(self):
        """Wait for the display to be ready."""
        start_time = time.time()
        while self.GPIO.input(config.PIN_BUSY) == self.GPIO.LOW:
            time.sleep(0.01)
            if (time.time() - start_time) * 1000 > config.BUSY_TIMEOUT_MS:
                print("Warning: Busy timeout")
                break

    def _send_command(self, command):
        """Send a command byte to the display."""
        self.GPIO.output(config.PIN_DC, self.GPIO.LOW)
        self.GPIO.output(config.PIN_CS, self.GPIO.LOW)
        self.spi.writebytes([command])
        self.GPIO.output(config.PIN_CS, self.GPIO.HIGH)

    def _send_data(self, data):
        """Send data byte(s) to the display."""
        self.GPIO.output(config.PIN_DC, self.GPIO.HIGH)
        self.GPIO.output(config.PIN_CS, self.GPIO.LOW)
        if isinstance(data, int):
            self.spi.writebytes([data])
        else:
            # Send in chunks to avoid SPI buffer limits
            chunk_size = 4096
            for i in range(0, len(data), chunk_size):
                self.spi.writebytes(list(data[i:i + chunk_size]))
        self.GPIO.output(config.PIN_CS, self.GPIO.HIGH)

    def _init_display(self):
        """Initialize display registers for B/W mode."""
        # Power setting
        self._send_command(self.POWER_SETTING)
        self._send_data(0x07)
        self._send_data(0x07)
        self._send_data(0x3F)
        self._send_data(0x3F)

        # Power on
        self._send_command(self.POWER_ON)
        time.sleep(0.1)
        self._wait_until_idle()

        # Panel setting - B/W mode
        self._send_command(self.PANEL_SETTING)
        self._send_data(0x1F)

        # Resolution setting
        self._send_command(self.RESOLUTION_SETTING)
        self._send_data(self.width >> 8)
        self._send_data(self.width & 0xFF)
        self._send_data(self.height >> 8)
        self._send_data(self.height & 0xFF)

        # VCOM and data interval setting
        self._send_command(self.VCOM_AND_DATA_INTERVAL_SETTING)
        self._send_data(0x10)
        self._send_data(0x07)

        # TCON setting
        self._send_command(self.TCON_SETTING)
        self._send_data(0x22)

    def clear(self):
        """Clear the display to white."""
        buf_size = (self.width * self.height) // 8
        white_buf = [0xFF] * buf_size

        # Send black channel (all white)
        self._send_command(self.DATA_START_TRANSMISSION_1)
        self._send_data(white_buf)

        # Send red channel (all white - not used but required)
        self._send_command(self.DATA_START_TRANSMISSION_2)
        self._send_data(white_buf)

        # Refresh
        self._refresh()

    def display(self, image):
        """Display a PIL Image on the e-ink screen.

        Args:
            image: PIL Image in mode '1' (1-bit pixels, black and white)
        """
        if image.mode != '1':
            image = image.convert('1')

        # Ensure correct size
        if image.size != (self.width, self.height):
            raise ValueError(f"Image must be {self.width}x{self.height}")

        # Convert image to buffer
        # In mode '1': 0 = black, 255 = white
        # E-ink expects: 0 = black, 1 = white (packed into bytes)
        pixels = image.load()
        buf = []

        for y in range(self.height):
            for x in range(0, self.width, 8):
                byte = 0
                for bit in range(8):
                    if x + bit < self.width:
                        # White pixel = 1, Black pixel = 0
                        if pixels[x + bit, y] != 0:
                            byte |= (0x80 >> bit)
                buf.append(byte)

        # Send black channel
        self._send_command(self.DATA_START_TRANSMISSION_1)
        self._send_data(buf)

        # Send red channel (same as black for B/W mode)
        self._send_command(self.DATA_START_TRANSMISSION_2)
        self._send_data(buf)

        # Refresh display
        self._refresh()

    def _refresh(self):
        """Trigger a display refresh."""
        self._send_command(self.DISPLAY_REFRESH)
        time.sleep(0.1)
        self._wait_until_idle()

    def sleep(self):
        """Put the display into deep sleep mode."""
        self._send_command(self.POWER_OFF)
        self._wait_until_idle()
        self._send_command(self.DEEP_SLEEP)
        self._send_data(0xA5)  # Check code

    def close(self):
        """Clean up GPIO and SPI."""
        if self.spi:
            self.spi.close()
        if self.GPIO:
            self.GPIO.cleanup()


# For testing without hardware
class MockEinkDisplay:
    """Mock display for testing without hardware."""

    def __init__(self):
        self.width = config.DISPLAY_WIDTH
        self.height = config.DISPLAY_HEIGHT
        self.last_image = None

    def init(self):
        print(f"[Mock] Display initialized ({self.width}x{self.height})")

    def clear(self):
        print("[Mock] Display cleared")

    def display(self, image):
        self.last_image = image
        print(f"[Mock] Displaying image ({image.size})")
        # Optionally save to file for inspection
        image.save("mock_display_output.png")
        print("[Mock] Saved to mock_display_output.png")

    def sleep(self):
        print("[Mock] Display entering sleep mode")

    def close(self):
        print("[Mock] Display closed")
