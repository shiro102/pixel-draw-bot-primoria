"""Choosing a palette swatch when the photographed gray is slightly off."""
import unittest

from drawbot.palette import closest_swatch


GRAYS = [(34, 34, 34), (51, 51, 51), (68, 68, 68)]


class ClosestSwatchTests(unittest.TestCase):
    def test_shaded_gray_uses_the_nearer_hex(self):
        """#333333 photographed as 60 is past the old limit of 8, but still the nearer hex."""
        swatches = [
            {"color": (60, 60, 60), "x": 10, "y": 20},
            {"color": (70, 70, 70), "x": 40, "y": 20},
        ]
        chosen = closest_swatch(swatches, (51, 51, 51), GRAYS)
        self.assertEqual((chosen["x"], chosen["y"]), (10, 20))

    def test_exact_neighbor_is_not_the_requested_gray(self):
        swatches = [{"color": (68, 68, 68), "x": 40, "y": 20}]
        self.assertIsNone(closest_swatch(swatches, (51, 51, 51), GRAYS))
