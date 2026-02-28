#!/usr/bin/env python3
"""Hebrew Clock E-Ink Display - Main Entry Point.

Displays the current time in Hebrew on a 7.5" e-ink display.
Designed for Jetson Nano with HINK-E075A07-A0 (SSD1677) display.
"""

import argparse
import datetime
import signal
import sys
import time

import config
from hebrew_clock import get_time_string


def create_display(mock=False):
    """Create display driver instance.

    Args:
        mock: If True, use mock display for testing without hardware
    """
    if mock:
        from eink_driver import MockEinkDisplay
        return MockEinkDisplay()
    else:
        from eink_driver import EinkDisplay
        return EinkDisplay()


def create_renderer():
    """Create renderer instance."""
    from display_renderer import DisplayRenderer
    return DisplayRenderer()


def run_clock(display, renderer, test_mode=False):
    """Main clock loop.

    Args:
        display: EinkDisplay or MockEinkDisplay instance
        renderer: DisplayRenderer instance
        test_mode: If True, run once and exit
    """
    last_minute = -1

    print("Hebrew Clock started. Press Ctrl+C to exit.")

    # Signal handler for graceful shutdown
    def signal_handler(sig, frame):
        print("\nShutting down...")
        display.sleep()
        display.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Initial display
    display.init()
    display.clear()

    while True:
        now = datetime.datetime.now()
        hour24 = now.hour
        minute = now.minute

        # Only update when minute changes
        if minute != last_minute:
            last_minute = minute

            # Generate Hebrew time string
            time_string = get_time_string(hour24, minute)
            print(f"[{now.strftime('%H:%M:%S')}] {time_string}")

            # Render to image
            image = renderer.render(time_string)

            # Send to display
            display.display(image)

            if test_mode:
                print("Test mode: exiting after one update")
                break

        # Sleep before next check
        time.sleep(config.REFRESH_CHECK_INTERVAL)

    # Cleanup
    display.sleep()
    display.close()


def main():
    """Parse arguments and run the clock."""
    parser = argparse.ArgumentParser(
        description="Hebrew Clock E-Ink Display",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              # Run on real hardware
  python main.py --mock       # Test without hardware
  python main.py --test       # Run once and exit
  python main.py --mock --test  # Test rendering once
        """
    )
    parser.add_argument(
        '--mock',
        action='store_true',
        help='Use mock display for testing without hardware'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run once and exit (for testing)'
    )

    args = parser.parse_args()

    try:
        display = create_display(mock=args.mock)
        renderer = create_renderer()
        run_clock(display, renderer, test_mode=args.test)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nMake sure the font file is in place:")
        print(f"  {config.FONT_PATH}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
