"""Snap hovered points to the real corner cells of a synthetic canvas."""
import unittest

from PIL import Image

from drawbot.corners import grab_region, snap_corners

CELL = 8
GRID = 32
SIDE = CELL * GRID
LEFT_PAD = 30
TOP_PAD = 40
RIGHT_PAD = 30
BOTTOM_PAD = 40
YELLOW_W = 14
BEIGE = (212, 196, 168)
YELLOW = (240, 200, 30)
DARK = (24, 26, 34)
LIGHT = (210, 210, 210)
FLAT = (250, 80, 80)


def _canvas(scrollbars=False):
    """Beige frame, optional yellow scroll bars, and a grid with one flat block."""
    right_pad = RIGHT_PAD
    bottom_pad = BOTTOM_PAD
    if scrollbars:
        right_pad = YELLOW_W
        bottom_pad = 20
    width = LEFT_PAD + SIDE + right_pad
    height = TOP_PAD + SIDE + bottom_pad
    image = Image.new("RGB", (width, height), BEIGE)
    pixels = image.load()
    for y in range(TOP_PAD, TOP_PAD + SIDE):
        for x in range(LEFT_PAD - YELLOW_W, LEFT_PAD):
            pixels[x, y] = YELLOW
    for row in range(GRID):
        for col in range(GRID):
            if 4 <= row <= 10 and 4 <= col <= 10:
                color = FLAT
            elif abs(row - GRID // 2) <= 1:
                color = LIGHT if col % 2 else DARK
            else:
                color = DARK
            x0 = LEFT_PAD + col * CELL
            y0 = TOP_PAD + row * CELL
            for y in range(y0, y0 + CELL):
                for x in range(x0, x0 + CELL):
                    pixels[x, y] = color
    if scrollbars:
        for y in range(TOP_PAD, TOP_PAD + SIDE):
            for x in range(LEFT_PAD + SIDE, LEFT_PAD + SIDE + YELLOW_W):
                pixels[x, y] = YELLOW
        for y in range(TOP_PAD + SIDE, height):
            for x in range(LEFT_PAD - YELLOW_W, LEFT_PAD + SIDE + YELLOW_W):
                pixels[x, y] = YELLOW
    return image


def _center(col, row):
    return (LEFT_PAD + col * CELL + CELL / 2, TOP_PAD + row * CELL + CELL / 2)


class SnapCornersTests(unittest.TestCase):
    def test_asymmetric_screenshot_scale_still_snaps(self):
        source = _canvas(scrollbars=True)
        image = source.resize((source.width * 2, int(source.height * 1.97)), Image.Resampling.NEAREST)
        origin = (50, 50)
        scale_x = 2
        scale_y = image.height / source.height

        def screen(point):
            return (origin[0] + point[0], origin[1] + point[1])

        result = snap_corners(
            image,
            screen(_center(1, 1)),
            screen(_center(GRID - 1, GRID - 1)),
            GRID,
            origin,
            scale_x,
            scale_y,
        )
        self.assertTrue(result["ok"], result)

    def test_second_cell_from_corner_with_scrollbars(self):
        """Primoria often shows yellow bars beside the grid; (1,1) seeds must still snap."""
        image = _canvas(scrollbars=True)
        result = snap_corners(
            image,
            _center(1, 1),
            _center(GRID - 1, GRID - 1),
            GRID,
        )
        self.assertTrue(result["ok"], result)
        top_left = _center(0, 0)
        bottom_right = _center(GRID - 1, GRID - 1)
        self.assertAlmostEqual(result["top_left"][0], top_left[0], delta=1)
        self.assertAlmostEqual(result["top_left"][1], top_left[1], delta=1)
        self.assertAlmostEqual(result["bottom_right"][0], bottom_right[0], delta=1)
        self.assertAlmostEqual(result["bottom_right"][1], bottom_right[1], delta=1)

    def test_inset_seed_snaps_to_the_corner_cell(self):
        source = _canvas()
        image = source.resize((source.width * 2, source.height * 2), Image.Resampling.NEAREST)
        origin = (100, 50)
        scale = 2

        def screen(point):
            return (origin[0] + point[0], origin[1] + point[1])

        # Three cells in from each corner. The flat block and the yellow bar
        # sit in this picture and must not become the border.
        result = snap_corners(
            image,
            screen(_center(3, 3)),
            screen(_center(GRID - 4, GRID - 4)),
            GRID,
            origin,
            scale,
            scale,
        )
        self.assertTrue(result["ok"], result)
        top_left = screen(_center(0, 0))
        bottom_right = screen(_center(GRID - 1, GRID - 1))
        self.assertAlmostEqual(result["top_left"][0], top_left[0], delta=1)
        self.assertAlmostEqual(result["top_left"][1], top_left[1], delta=1)
        self.assertAlmostEqual(result["bottom_right"][0], bottom_right[0], delta=1)
        self.assertAlmostEqual(result["bottom_right"][1], bottom_right[1], delta=1)
        self.assertAlmostEqual(result["step_x"], CELL, delta=0.25)
        self.assertAlmostEqual(result["step_y"], CELL, delta=0.25)

    def test_corner_seed_stays_on_that_cell(self):
        result = snap_corners(_canvas(), _center(0, 0), _center(GRID - 1, GRID - 1), GRID)
        self.assertTrue(result["ok"], result)
        top_left = _center(0, 0)
        bottom_right = _center(GRID - 1, GRID - 1)
        self.assertAlmostEqual(result["top_left"][0], top_left[0], delta=1)
        self.assertAlmostEqual(result["top_left"][1], top_left[1], delta=1)
        self.assertAlmostEqual(result["bottom_right"][0], bottom_right[0], delta=1)
        self.assertAlmostEqual(result["bottom_right"][1], bottom_right[1], delta=1)

    def test_wrong_grid_count_is_rejected(self):
        result = snap_corners(_canvas(), _center(0, 0), _center(GRID - 1, GRID - 1), GRID // 2)
        self.assertFalse(result["ok"])
        self.assertIn(result["reason"], ("grid", "square"))

    def test_seed_outside_the_canvas_is_rejected(self):
        outside = (LEFT_PAD + 30, TOP_PAD - 10)
        result = snap_corners(_canvas(), outside, _center(GRID - 1, GRID - 1), GRID)
        self.assertFalse(result["ok"])
        self.assertIn(result["reason"], ("bounds", "edge"))

    def test_photo_that_cuts_the_edge_off_needs_a_wider_shot(self):
        inset = 2 * CELL
        crop = _canvas().crop((LEFT_PAD + inset, TOP_PAD + inset, LEFT_PAD + SIDE - inset, TOP_PAD + SIDE - inset))
        top_left = (3 * CELL + CELL / 2, 3 * CELL + CELL / 2)
        bottom_right = (crop.width - 3 * CELL - CELL / 2, crop.height - 3 * CELL - CELL / 2)
        result = snap_corners(crop, top_left, bottom_right, GRID)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "bounds")


class GrabRegionTests(unittest.TestCase):
    def test_region_expands_by_at_least_80_and_clips_to_the_screen(self):
        box = grab_region((100, 100), (300, 300), (0, 0, 1000, 1000))
        self.assertEqual(box, (20, 20, 380, 380))

    def test_wider_region_uses_a_larger_margin(self):
        box = grab_region((100, 100), (300, 300), (0, 0, 1000, 1000), wider=True)
        self.assertEqual(box, (0, 0, 460, 460))


if __name__ == "__main__":
    unittest.main()
