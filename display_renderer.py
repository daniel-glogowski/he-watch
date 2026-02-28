"""PIL-based text rendering for Hebrew clock display."""

import os
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display
import arabic_reshaper
import config


class DisplayRenderer:
    """Renders Hebrew text to PIL Image for e-ink display."""

    def __init__(self):
        """Initialize the renderer with font."""
        self.width = config.DISPLAY_WIDTH
        self.height = config.DISPLAY_HEIGHT
        self.font_path = config.FONT_PATH
        self.base_font_size = config.FONT_SIZE

        # Verify font exists
        if not os.path.exists(self.font_path):
            raise FileNotFoundError(
                f"Font not found: {self.font_path}\n"
                "Please download Noto Serif Hebrew from:\n"
                "https://fonts.google.com/noto/specimen/Noto+Serif+Hebrew"
            )

        self._load_font(self.base_font_size)

    def _load_font(self, size):
        """Load the Hebrew font at specified size."""
        self.font = ImageFont.truetype(self.font_path, size)
        self.current_font_size = size

    def _prepare_hebrew_text(self, text):
        """Prepare Hebrew text for proper RTL rendering.

        PIL doesn't natively support RTL, so we need to:
        1. Reshape the text (handles character forms)
        2. Apply BiDi algorithm (reverses display order)
        """
        # Reshape for proper character connections
        reshaped = arabic_reshaper.reshape(text)
        # Apply BiDi algorithm for correct display order
        bidi_text = get_display(reshaped)
        return bidi_text

    def _calculate_font_size(self, text, max_width_ratio=0.85):
        """Calculate optimal font size to fit text within display.

        Args:
            text: The text to render
            max_width_ratio: Maximum width as ratio of display width

        Returns:
            Optimal font size
        """
        max_width = int(self.width * max_width_ratio)
        prepared_text = self._prepare_hebrew_text(text)

        # Start with base size and reduce if needed
        size = self.base_font_size

        while size > 20:  # Minimum readable size
            test_font = ImageFont.truetype(self.font_path, size)
            bbox = test_font.getbbox(prepared_text)
            text_width = bbox[2] - bbox[0]

            if text_width <= max_width:
                return size

            size -= 4

        return size

    def render(self, text):
        """Render Hebrew text to a PIL Image.

        Args:
            text: Hebrew time string to render

        Returns:
            PIL Image in mode '1' (1-bit black and white)
        """
        # Create white background image
        image = Image.new('1', (self.width, self.height), 1)  # 1 = white
        draw = ImageDraw.Draw(image)

        # Prepare text for RTL rendering
        prepared_text = self._prepare_hebrew_text(text)

        # Calculate optimal font size
        font_size = self._calculate_font_size(text)
        if font_size != self.current_font_size:
            self._load_font(font_size)

        # Get text bounding box for centering
        bbox = self.font.getbbox(prepared_text)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Calculate centered position
        x = (self.width - text_width) // 2 - bbox[0]
        y = (self.height - text_height) // 2 - bbox[1]

        # Draw black text on white background
        draw.text((x, y), prepared_text, font=self.font, fill=0)  # 0 = black

        return image

    def render_multiline(self, text, line_spacing=1.4):
        """Render multi-line Hebrew text (if needed for long strings).

        Args:
            text: Hebrew time string to render
            line_spacing: Line height multiplier

        Returns:
            PIL Image in mode '1' (1-bit black and white)
        """
        # Create white background image
        image = Image.new('1', (self.width, self.height), 1)
        draw = ImageDraw.Draw(image)

        # Prepare text for RTL rendering
        prepared_text = self._prepare_hebrew_text(text)

        # Split into words and try to fit on multiple lines if needed
        words = prepared_text.split()

        # Try single line first
        font_size = self._calculate_font_size(text, max_width_ratio=0.90)

        if font_size >= 40:  # Acceptable size for single line
            return self.render(text)

        # Need multiple lines - split roughly in half
        mid = len(words) // 2
        line1 = ' '.join(words[:mid])
        line2 = ' '.join(words[mid:])

        # Calculate font size for two lines
        max_width = int(self.width * 0.85)
        size = self.base_font_size

        while size > 30:
            test_font = ImageFont.truetype(self.font_path, size)
            bbox1 = test_font.getbbox(line1)
            bbox2 = test_font.getbbox(line2)
            w1 = bbox1[2] - bbox1[0]
            w2 = bbox2[2] - bbox2[0]

            if max(w1, w2) <= max_width:
                break
            size -= 4

        self._load_font(size)

        # Calculate line heights
        bbox = self.font.getbbox(line1)
        line_height = int((bbox[3] - bbox[1]) * line_spacing)

        # Total height of both lines
        total_height = line_height * 2

        # Starting Y position (centered)
        start_y = (self.height - total_height) // 2

        # Draw each line centered
        for i, line in enumerate([line1, line2]):
            bbox = self.font.getbbox(line)
            text_width = bbox[2] - bbox[0]
            x = (self.width - text_width) // 2 - bbox[0]
            y = start_y + (i * line_height) - bbox[1]
            draw.text((x, y), line, font=self.font, fill=0)

        return image


# For testing
if __name__ == '__main__':
    try:
        renderer = DisplayRenderer()

        # Test rendering
        test_strings = [
            'חֲצוֹת',
            'שְׁתֵּים עֶשְׂרֵה וָחֵצִי בַּבֹּקֶר',
            'רֶבַע לְאַחַת אַחַר הַצָּהֳרַיִם',
        ]

        for i, text in enumerate(test_strings):
            image = renderer.render(text)
            filename = f"test_render_{i}.png"
            image.save(filename)
            print(f"Saved: {filename} - '{text}'")

    except FileNotFoundError as e:
        print(e)
        print("\nTo test rendering, download the font first.")
