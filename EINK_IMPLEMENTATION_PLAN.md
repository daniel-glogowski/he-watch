# Hebrew Clock E-Ink Display Refactoring Plan

## Overview
Refactor the Hebrew clock web application to run on a Jetson Nano with a 7.5" HINK-E075A07-A0 e-ink display (880x528, SSD1677 driver, Black/White only).

## Hardware Setup

### Display Specifications
- Model: HINK-E075A07-A0
- Resolution: 880x528 pixels
- Driver chip: SSD1677
- Interface: SPI (24-pin)
- Colors: Black/White/Red (using B/W only)

### Jetson Nano GPIO Wiring (40-pin header)
| E-Ink Pin | Function | Jetson Nano Pin |
|-----------|----------|-----------------|
| VCC       | 3.3V     | Pin 1 (3.3V)    |
| GND       | Ground   | Pin 6 (GND)     |
| DIN       | SPI MOSI | Pin 19 (SPI1_MOSI) |
| CLK       | SPI CLK  | Pin 23 (SPI1_CLK)  |
| CS        | Chip Sel | Pin 24 (SPI1_CS0)  |
| DC        | Data/Cmd | Pin 22 (GPIO25)    |
| RST       | Reset    | Pin 18 (GPIO24)    |
| BUSY      | Busy     | Pin 16 (GPIO23)    |

## Project Structure

```
he-watch/
├── index.html              # Original web version (keep for reference)
├── main.py                 # Main entry point
├── hebrew_clock.py         # Hebrew time logic (ported from JS)
├── eink_driver.py          # SSD1677 e-ink display driver
├── display_renderer.py     # PIL-based text rendering
├── config.py               # Pin assignments, fonts, settings
├── fonts/
│   └── NotoSerifHebrew-Regular.ttf
└── requirements.txt
```

## Implementation Steps

### Step 1: Create `config.py` - Configuration and constants
- GPIO pin definitions for Jetson Nano
- Display dimensions (880x528)
- Font path and size settings
- Refresh interval (60 seconds - only update on minute change)

### Step 2: Create `eink_driver.py` - SSD1677 Display Driver
- SPI initialization for Jetson Nano
- GPIO setup using Jetson.GPIO library
- Display initialization sequence for SSD1677
- Functions: `init()`, `clear()`, `display(image)`, `sleep()`
- Full refresh implementation (no partial refresh for simplicity)

### Step 3: Create `hebrew_clock.py` - Hebrew Time Logic
Port from JavaScript:
- `HOURS` dictionary (feminine forms)
- `TO_HOURS` dictionary (with lamed prefix)
- `MINUTE_UNITS` dictionary
- `TIME_OF_DAY` dictionary
- `get_time_of_day(hour24, minute)` function
- `get_hour_12(hour24)` function
- `is_to_form(minute)` function
- `format_minutes(minute)` function
- `get_to_phrase(minute)` function
- `get_time_string(hour24, minute)` - main function

### Step 4: Create `display_renderer.py` - Text Rendering
- Load Hebrew font (Noto Serif Hebrew with nikkud support)
- Create 880x528 PIL Image (mode '1' for B/W)
- Center Hebrew text (RTL) on display
- Use `arabic_reshaper` + `python-bidi` for proper RTL rendering
- Return image buffer for e-ink display

### Step 5: Create `main.py` - Main Loop
```python
# Pseudocode structure
1. Initialize e-ink display
2. Clear display
3. last_minute = -1
4. Loop:
   a. Get current time
   b. If minute != last_minute:
      - Generate Hebrew time string
      - Render to image
      - Send to e-ink display
      - last_minute = minute
   c. Sleep for 1 second
```

### Step 6: Create `requirements.txt`
```
Pillow>=9.0.0
Jetson.GPIO
spidev
python-bidi
arabic-reshaper
```

## Key Technical Decisions

### Font Selection
Use **Noto Serif Hebrew** (same as web version) - supports nikkud (vowel marks) which are essential for the Hebrew text.

### RTL Text Handling
PIL doesn't natively support RTL. Use:
1. `arabic_reshaper` - Reshapes Arabic/Hebrew characters
2. `python-bidi` - Applies BiDi algorithm for correct display order

### E-Ink Refresh Strategy
- Full refresh only (prevents ghosting on 3-color displays)
- Update only when minute changes (max 1 refresh per minute)
- E-ink refresh takes ~15-20 seconds for 3-color, but since we're using B/W only, can use faster B/W mode (~2-3 seconds)

### Display Layout
- White background
- Black text, centered horizontally and vertically
- Font size: ~72-96pt (calculated to fit comfortably)

## Files to Modify/Create

| File | Action | Purpose |
|------|--------|---------|
| `config.py` | Create | GPIO pins, display settings |
| `eink_driver.py` | Create | SSD1677 hardware driver |
| `hebrew_clock.py` | Create | Hebrew time logic (port from JS) |
| `display_renderer.py` | Create | PIL text rendering |
| `main.py` | Create | Application entry point |
| `requirements.txt` | Create | Python dependencies |
| `fonts/NotoSerifHebrew-Regular.ttf` | Download | Hebrew font file |

## Verification Plan

1. **Unit test Hebrew logic**: Run `hebrew_clock.py` standalone, test various times
2. **Test rendering**: Generate test images without hardware
3. **Hardware test**: Display test pattern on e-ink
4. **Integration test**: Run full application, verify time updates correctly
5. **Long-running test**: Let it run for several hours to verify stability

## Dependencies

- Python 3.8+
- Jetson.GPIO (Jetson Nano GPIO library)
- spidev (SPI interface)
- Pillow (image rendering)
- python-bidi (RTL support)
- arabic-reshaper (text reshaping)

## Reference Links

- [Waveshare 7.5inch HD e-Paper HAT Wiki](https://www.waveshare.com/wiki/7.5inch_HD_e-Paper_HAT)
- [GxEPD2 Library (SSD1677 support)](https://github.com/ZinggJM/GxEPD2)
- [HINKeinkDisplayLibrary](https://github.com/atc1441/HINKeinkDisplayLibrary)
- [Waveshare e-Paper Python Library](https://github.com/waveshare/e-Paper)

## Notes

- The original `index.html` will be kept for reference
- The SSD1677 driver may need adjustment based on exact display variant
- Consider adding systemd service for auto-start on boot
