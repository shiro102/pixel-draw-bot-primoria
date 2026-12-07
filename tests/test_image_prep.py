"""Palette mapping: nearest-color with pre-blur and despeckle, no dithering."""
import unittest

from PIL import Image

from drawbot.image_prep import map_image_to_palette, nearest_palette_color


PALETTE = [
    (60, 40, 30),
    (120, 80, 60),
    (180, 130, 100),
    (230, 190, 160),
]


class MapImageToPaletteTests(unittest.TestCase):
    def test_every_output_pixel_is_a_palette_color(self):
        """All output pixels must come from the supplied palette."""
        gradient = Image.new("RGB", (32, 8))
        px = gradient.load()
        for x in range(32):
            level = int(40 + x * 5)
            for y in range(8):
                px[x, y] = (level + 40, level + 10, max(0, level - 10))
        result = map_image_to_palette(gradient, PALETTE)
        allowed = {tuple(int(c) for c in rgb) for rgb in PALETTE}
        for pixel in result.get_flattened_data():
            self.assertIn(tuple(pixel), allowed)

    def test_no_isolated_speckle_pixels(self):
        """solid mode: flat-color block should have no isolated pixels."""
        # Reference mode uses diffusion so isolated pixels are expected there;
        # solid mode is the clean no-diffusion path.
        block = Image.new("RGB", (10, 10), (140, 95, 70))
        result = map_image_to_palette(block, PALETTE, mode="solid")
        px = result.load()
        for y in range(1, result.height - 1):
            for x in range(1, result.width - 1):
                neighbors = {px[x - 1, y], px[x + 1, y], px[x, y - 1], px[x, y + 1]}
                isolated = px[x, y] not in neighbors
                self.assertFalse(isolated, f"Isolated speckle at ({x},{y}): {px[x, y]}")

    def test_smooth_gradient_uses_multiple_palette_colors(self):
        """A wide gradient should map to more than one palette entry."""
        gradient = Image.new("RGB", (40, 1))
        px = gradient.load()
        for x in range(40):
            level = int(x * 5.5)
            px[x, 0] = (min(255, level + 50), min(255, level + 20), max(0, level - 10))
        result = map_image_to_palette(gradient, PALETTE)
        unique = set(result.get_flattened_data())
        self.assertGreater(len(unique), 1, "Gradient should map to more than one color")


if __name__ == "__main__":
    unittest.main()