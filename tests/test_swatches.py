"""Debug capture for failed palette grabs."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from drawbot.swatches import save_palette_capture_debug


class PaletteCaptureDebugTests(unittest.TestCase):
    def test_writes_image_and_reports_swatch_count(self):
        shot = Image.new("RGB", (40, 30), (80, 90, 100))
        swatches = [{"color": (255, 0, 0), "x": 10, "y": 15}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "debug.png"
            with patch("drawbot.swatches.say") as printed:
                save_palette_capture_debug(shot, swatches, output_path=str(path))
            self.assertTrue(path.is_file())
            lines = [call.args[1] for call in printed.call_args_list]
            self.assertTrue(any("1" in line for line in lines))


if __name__ == "__main__":
    unittest.main()