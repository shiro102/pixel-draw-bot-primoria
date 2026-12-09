"""Language choice and Vietnamese lines."""
import unittest
from string import Formatter
from unittest.mock import patch

from drawbot.console import say
from drawbot.i18n import (
    _TEXT,
    choose_language,
    fold,
    language,
    means_auto,
    means_manual,
    means_manual_paint,
    means_no,
    means_yes,
    means_remark,
    means_skip,
    set_language,
    t,
)


class LanguageTests(unittest.TestCase):
    def tearDown(self):
        set_language("en")

    def test_every_english_line_has_vietnamese(self):
        self.assertEqual(set(_TEXT["en"]), set(_TEXT["vi"]))

    def test_every_template_can_be_filled(self):
        for catalog in _TEXT.values():
            for template in catalog.values():
                fields = [name for _, name, _, _ in Formatter().parse(template) if name]
                template.format(**{name: 3 for name in fields})

    def test_vietnamese_is_the_second_language(self):
        self.assertEqual(t("choose_screen"), "Choose your screen size.")
        set_language("vi")
        self.assertEqual(language(), "vi")
        self.assertEqual(t("choose_screen"), "Chọn kích thước cửa sổ game.")

    def test_answers_ignore_accents(self):
        self.assertTrue(means_yes(""))
        self.assertTrue(means_yes("Có"))
        self.assertFalse(means_yes("N"))
        self.assertTrue(means_no("Không"))
        self.assertTrue(means_manual("thủ công"))
        self.assertTrue(means_auto("tự động"))
        self.assertTrue(means_manual_paint("2"))
        self.assertTrue(means_skip("bỏ qua"))
        self.assertTrue(means_skip("skip"))
        self.assertFalse(means_skip(""))
        self.assertTrue(means_remark("lại"))
        self.assertTrue(means_remark("again"))
        self.assertFalse(means_remark(""))
        self.assertEqual(fold("2560 nhân 1440"), "2560 nhan 1440")

    def test_enter_keeps_english_and_2_selects_vietnamese(self):
        with patch("drawbot.console.ask", return_value=""), patch("drawbot.console.say"):
            choose_language()
        self.assertEqual(language(), "en")

        with patch("drawbot.console.ask", return_value="2"), patch("drawbot.console.say"):
            choose_language()
        self.assertEqual(language(), "vi")
        self.assertEqual(t("language_set"), "Dùng tiếng Việt.")

    def test_square_step_shows_three_decimal_places(self):
        english = t("square_step", step_x=7.5, step_y=7.53125)
        self.assertIn("7.500", english)
        self.assertIn("7.531", english)
        set_language("vi")
        vietnamese = t("square_step", step_x=7.5, step_y=7.53125)
        self.assertIn("7.500", vietnamese)
        self.assertIn("7.531", vietnamese)

    def test_warning_line_stays_capital_in_vietnamese(self):
        set_language("vi")
        with patch("builtins.print") as printed:
            say("warn", t("squares_unequal"))
        line = printed.call_args.args[0]
        self.assertIn("[ CẢNH BÁO ]", line)
        self.assertIn("CÁC Ô KHÔNG ĐỀU", line)
        self.assertNotIn("Các ô", line)


if __name__ == "__main__":
    unittest.main()
