# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Hebrew Clock for e-ink display. Displays the current time in Hebrew with proper nikkud (vowel marks) on a 7.5" HINK-E075A07-A0 e-ink display (880x528, SSD1677 driver) connected to a Jetson Orin Nano via Waveshare e-Paper Driver HAT.

## Commands

```bash
# Run on actual hardware (Jetson Orin Nano)
python main.py

# Run in mock mode (testing without hardware)
python main.py --mock

# Run once and exit (for testing)
python main.py --mock --test

# Test Hebrew time logic standalone
python hebrew_clock.py

# Test rendering standalone
python display_renderer.py
```

## Architecture

The codebase has two implementations of the Hebrew clock:
- **`index.html`**: Original web version (JavaScript) - for reference
- **Python modules**: E-ink display version for Jetson Orin Nano

### Python Module Flow

```
main.py → hebrew_clock.py → display_renderer.py → eink_driver.py
           (time logic)      (PIL rendering)      (SPI to display)
```

- **`hebrew_clock.py`**: Converts 24h time to Hebrew text with proper grammar (feminine hour forms, "to" form for minutes 35/40/45/50/55/59, time-of-day phrases)
- **`display_renderer.py`**: Renders Hebrew text to 1-bit PIL Image using Noto Serif Hebrew font. Uses `python-bidi` and `arabic-reshaper` for RTL support since PIL doesn't natively handle RTL
- **`eink_driver.py`**: SSD1677 driver with SPI communication. Contains both `EinkDisplay` (real hardware) and `MockEinkDisplay` (saves PNG for testing)
- **`config.py`**: GPIO pins (BCM numbering), SPI settings, display dimensions, font path

### Hebrew Time Format

Uses "to" form at minutes 35, 40, 45, 50, 55, 59 (e.g., "quarter to ten"). Otherwise uses forward counting. Special cases for midnight (חֲצוֹת) and noon (צָהֳרַיִם). Time-of-day suffix varies by hour (morning/afternoon/evening/night).

## Font Requirement

The font must be placed at `fonts/NotoSerifHebrew-Regular.ttf`. Download from Google Fonts if missing.
