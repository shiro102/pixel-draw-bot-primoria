"""Outer canvas corners become the cell step and the first cell center."""
import unittest
from types import SimpleNamespace

from drawbot.platform import grid_from_canvas_corners


class GridFromCanvasCornersTests(unittest.TestCase):
    def test_span_divides_by_grid_and_clicks_sit_half_a_cell_in(self):
        origin, step_x, step_y = grid_from_canvas_corners(
            SimpleNamespace(x=0, y=0),
            SimpleNamespace(x=320, y=320),
            32,
        )
        self.assertEqual(step_x, 10)
        self.assertEqual(step_y, 10)
        self.assertEqual((origin.x, origin.y), (5, 5))
        self.assertEqual(origin.x + 31 * step_x, 315)
        self.assertEqual(origin.y + 31 * step_y, 315)
