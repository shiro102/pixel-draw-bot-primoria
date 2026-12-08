"""Reference square size at 110% canvas height scale."""
import unittest

from drawbot.config import (
    GRID_OPTIONS,
    SCREEN_OPTIONS,
    ideal_square_step,
    step_near_ideal,
    use_screen,
)


class IdealSquareStepTests(unittest.TestCase):
    def tearDown(self):
        use_screen(1920, 1080)

    def test_every_screen_and_grid_has_a_reference_step(self):
        for screen in SCREEN_OPTIONS:
            for grid in GRID_OPTIONS:
                step = ideal_square_step(grid, screen)
                self.assertGreater(step, 0)

    def test_larger_canvas_uses_smaller_steps(self):
        use_screen(1920, 1080)
        self.assertGreater(ideal_square_step(32), ideal_square_step(64))

    def test_both_screens_use_the_same_128_grid_ideal(self):
        """A 128 grid is 6.0 px per cell at 110% on both window sizes."""
        for screen in SCREEN_OPTIONS:
            use_screen(*screen)
            self.assertAlmostEqual(ideal_square_step(128), 6.0, places=5)

    def test_step_near_ideal_allows_small_drift(self):
        ideal = 10.6
        self.assertTrue(step_near_ideal(10.6, 10.6, ideal))
        self.assertTrue(step_near_ideal(9.5, 9.5, ideal))
        self.assertFalse(step_near_ideal(8.0, 8.0, ideal))


if __name__ == "__main__":
    unittest.main()