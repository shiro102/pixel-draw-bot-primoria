"""Click-count behavior for palette swatches in draw_pixels."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from drawbot.painter import draw_pixels, paint_alignment_rows


def _draw(groups, reveal):
    clicks = []
    top_left = SimpleNamespace(x=100, y=200)
    with patch("drawbot.painter.reveal_swatch", side_effect=reveal), \
         patch("drawbot.painter.palette_center", return_value=(10, 10)), \
         patch("drawbot.painter.pg.click", side_effect=lambda x, y, **kw: clicks.append((x, y))), \
         patch("drawbot.painter.time.sleep"), \
         patch("drawbot.painter.ask", return_value=""), \
         patch("drawbot.painter.say"):
        draw_pixels(
            groups,
            top_left,
            step_x=10,
            step_y=10,
            palette_box=(0, 0, 100, 100),
            palette_colors=list(groups),
        )
    return clicks


class DrawPixelsFirstSwatchTests(unittest.TestCase):
    def test_manual_first_color_does_not_double_click_a_later_swatch(self):
        # More pixels sorts first. That color has no swatch, so the user picks it.
        blue = (0, 0, 255)
        red = (255, 0, 0)
        groups = {
            red: [(0, 0)],
            blue: [(1, 0), (2, 0)],
        }

        def reveal(_box, color, _palette_colors):
            if color == blue:
                return None
            return (50, 60)

        clicks = _draw(groups, reveal)
        swatch_clicks = [click for click in clicks if click == (50, 60)]
        self.assertEqual(swatch_clicks, [(50, 60)])

    def test_first_color_swatch_is_still_double_clicked(self):
        blue = (0, 0, 255)
        red = (255, 0, 0)
        groups = {
            red: [(0, 0)],
            blue: [(1, 0), (2, 0)],
        }

        def reveal(_box, color, _palette_colors):
            if color == blue:
                return (50, 60)
            return (70, 80)

        clicks = _draw(groups, reveal)
        self.assertEqual(clicks.count((50, 60)), 2)
        self.assertEqual(clicks.count((70, 80)), 1)


class PaintAlignmentRowsTests(unittest.TestCase):
    def test_clicks_first_two_rows_and_first_two_columns_once(self):
        clicks = []
        top_left = SimpleNamespace(x=100, y=200)
        with patch("drawbot.painter.pg.click", side_effect=lambda x, y, **kw: clicks.append((x, y))), \
             patch("drawbot.painter.esc_pressed", return_value=False):
            self.assertTrue(paint_alignment_rows(top_left, 10, 10, 5))

        expected = []
        for y in range(2):
            for x in range(5):
                expected.append((100 + x * 10, 200 + y * 10))
        for x in range(2):
            for y in range(2, 5):
                expected.append((100 + x * 10, 200 + y * 10))
        self.assertEqual(clicks, expected)

    def test_small_grid_does_not_repeat_the_corner(self):
        clicks = []
        top_left = SimpleNamespace(x=100, y=200)
        with patch("drawbot.painter.pg.click", side_effect=lambda x, y, **kw: clicks.append((x, y))), \
             patch("drawbot.painter.esc_pressed", return_value=False):
            paint_alignment_rows(top_left, 10, 10, 1)
        self.assertEqual(clicks, [(100, 200)])

    def test_selects_black_from_the_palette(self):
        chosen = []
        top_left = SimpleNamespace(x=100, y=200)
        with patch("drawbot.painter.palette_center", return_value=(10, 10)), \
             patch("drawbot.painter.reveal_swatch", side_effect=lambda box, color, colors: chosen.append(color) or (20, 30)), \
             patch("drawbot.painter.pg.click"), \
             patch("drawbot.painter.time.sleep"), \
             patch("drawbot.painter.esc_pressed", return_value=False):
            self.assertTrue(paint_alignment_rows(
                top_left, 10, 10, 2,
                palette_box=(0, 0, 40, 40),
                palette_colors=[(0, 0, 0)],
            ))
        self.assertEqual(chosen, [(0, 0, 0)])


if __name__ == "__main__":
    unittest.main()
