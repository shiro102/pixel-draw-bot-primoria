"""The red canvas outline sits on the two hovered corners."""
import unittest
from types import SimpleNamespace

from drawbot.overlay import (
    _CLICK_THROUGH,
    _extended_style,
    canvas_box_window,
    hide_canvas_box,
    show_canvas_box,
)


class CanvasBoxWindowTests(unittest.TestCase):
    def test_outline_lies_on_the_corners(self):
        window = canvas_box_window(
            SimpleNamespace(x=100, y=80),
            SimpleNamespace(x=420, y=400),
        )
        left, top = window["left"], window["top"]
        x0, y0, x1, y1 = window["outline"]
        self.assertEqual((left + x0, top + y0), (100, 80))
        self.assertEqual((left + x1, top + y1), (420, 400))
        self.assertGreaterEqual(window["width"], 320)
        self.assertGreaterEqual(window["height"], 320)

    def test_reversed_corners_still_frame_the_same_box(self):
        forward = canvas_box_window((10, 20), (110, 220))
        backward = canvas_box_window((110, 220), (10, 20))
        self.assertEqual(forward["left"], backward["left"])
        self.assertEqual(forward["top"], backward["top"])
        self.assertEqual(forward["width"], backward["width"])
        self.assertEqual(forward["height"], backward["height"])
        self.assertEqual(forward["outline"], backward["outline"])

    def test_outline_stays_click_through_until_hidden(self):
        shown = show_canvas_box(
            SimpleNamespace(x=40, y=40),
            SimpleNamespace(x=240, y=160),
        )
        try:
            self.assertIsNotNone(shown)
            self.assertEqual(_extended_style(shown.hwnd) & _CLICK_THROUGH, _CLICK_THROUGH)
        finally:
            hide_canvas_box()
