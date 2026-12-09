"""The red canvas outline is accepted before any black cells are painted."""
import unittest
from unittest.mock import patch

from drawbot.cli import _canvas_box_accepted


class CanvasBoxConfirmTests(unittest.TestCase):
    def test_enter_accepts_the_rectangle(self):
        with patch("drawbot.cli.ask", return_value=""), patch("drawbot.cli.say"):
            self.assertTrue(_canvas_box_accepted())

    def test_n_asks_for_the_corners_again(self):
        with patch("drawbot.cli.ask", return_value="N"), patch("drawbot.cli.say") as said:
            self.assertFalse(_canvas_box_accepted())
        said.assert_called()
