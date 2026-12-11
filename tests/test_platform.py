"""Outer canvas corners become the cell step and the first cell center."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from drawbot.platform import capture_position, grid_from_canvas_corners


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


class CapturePositionTests(unittest.TestCase):
    def _capture(self, keep_box):
        with patch("drawbot.platform.ask", return_value=""), \
             patch("drawbot.platform.say"), \
             patch("drawbot.platform.time.sleep"), \
             patch("drawbot.platform.pg.position", return_value=SimpleNamespace(x=1, y=2)), \
             patch("drawbot.overlay.start_crosshair", return_value=None), \
             patch("drawbot.overlay.hide_canvas_box") as hide:
            capture_position("hover", countdown=1, keep_box=keep_box)
        return hide

    def test_remarking_corners_keeps_the_red_rectangle(self):
        self._capture(keep_box=True).assert_not_called()

    def test_other_captures_clear_the_red_rectangle(self):
        self._capture(keep_box=False).assert_called_once()
