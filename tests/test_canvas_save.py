"""DrawPixel autosave codec: mip chain, image fit, and in-place pixel replace."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from drawbot.canvas_save import (
    CanvasSaveError,
    build_mip_chain,
    build_save,
    commit_save,
    display_image,
    fit_image,
    latest_save,
    list_saves,
    mip_chain_size,
    read_save,
    render_injection,
    replace_pixels,
    resolve_drawpixel_dir,
)
from drawbot.cli import ask_drawpixel_dir, ask_image_mode, parse_image_mode, run_inject


REAL_EMPTY = Path(
    r"D:\Games\Primoria\AppData\DrawPixel\e140071f-fb9b-4bfd-8b53-5c122bbee2ae"
)


def _pixel(buf, size, x, y):
    start = (y * size + x) * 4
    return buf[start:start + 4]


class MipChainTests(unittest.TestCase):
    def test_sizes_match_the_game_files(self):
        self.assertEqual(mip_chain_size(8), 340)
        self.assertEqual(mip_chain_size(32), 5460)
        self.assertEqual(mip_chain_size(128), 87380)

    def test_empty_canvas_stays_empty(self):
        chain = build_mip_chain(bytes(8 * 8 * 4), 8)
        self.assertEqual(chain, bytes(mip_chain_size(8)))

    def test_one_opaque_pixel_averages_with_integer_division(self):
        level0 = bytearray(2 * 2 * 4)
        level0[0:4] = bytes((10, 20, 30, 255))
        chain = build_mip_chain(bytes(level0), 2)
        self.assertEqual(chain[:4], bytes((10, 20, 30, 255)))
        self.assertEqual(chain[-4:], bytes((2, 5, 7, 63)))


class FitImageTests(unittest.TestCase):
    def test_canvas_sized_image_is_copied_and_clear_pixels_stay_empty(self):
        image = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
        image.putpixel((1, 1), (9, 9, 9, 0))
        image.putpixel((2, 2), (4, 5, 6, 255))
        level0 = fit_image(image, 4, flip=False)
        self.assertEqual(_pixel(level0, 4, 1, 1), bytes(4))
        self.assertEqual(_pixel(level0, 4, 2, 2), bytes((4, 5, 6, 255)))

    def test_smaller_image_is_centered(self):
        image = Image.new("RGBA", (2, 1), (255, 0, 0, 255))
        level0 = fit_image(image, 4, flip=False)
        self.assertEqual(_pixel(level0, 4, 0, 0), bytes(4))
        self.assertEqual(_pixel(level0, 4, 0, 1), bytes((255, 0, 0, 255)))
        self.assertEqual(_pixel(level0, 4, 3, 1), bytes((255, 0, 0, 255)))
        self.assertEqual(_pixel(level0, 4, 0, 3), bytes(4))

    def test_flip_puts_the_top_row_at_the_unity_top(self):
        image = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
        image.putpixel((0, 0), (255, 0, 0, 255))
        image.putpixel((0, 3), (0, 0, 255, 255))
        level0 = fit_image(image, 4, flip=True)
        self.assertEqual(_pixel(level0, 4, 0, 0), bytes((0, 0, 255, 255)))
        self.assertEqual(_pixel(level0, 4, 0, 3), bytes((255, 0, 0, 255)))
        shown = display_image(level0, 4, flip=True)
        self.assertEqual(shown.getpixel((0, 0)), (255, 0, 0, 255))
        self.assertEqual(shown.getpixel((0, 3)), (0, 0, 255, 255))


class SaveRoundTripTests(unittest.TestCase):
    def test_replace_keeps_the_wrapper_and_the_entity_id(self):
        entity = "11111111-1111-1111-1111-111111111111"
        blank = bytes(mip_chain_size(8))
        data = build_save(8, 8, entity, blank)
        info = read_save(data)
        self.assertEqual(info.width, 8)
        self.assertEqual(info.height, 8)
        self.assertEqual(info.entity_id, entity)

        level0 = bytearray(8 * 8 * 4)
        level0[0:4] = bytes((1, 2, 3, 255))
        chain = build_mip_chain(bytes(level0), 8)
        updated = replace_pixels(data, chain)
        self.assertEqual(updated[:info.pixel_offset], data[:info.pixel_offset])
        end = info.pixel_offset + info.pixel_length
        self.assertEqual(updated[end:], data[end:])
        again = read_save(updated)
        self.assertEqual(again.entity_id, entity)
        self.assertEqual(again.pixels[:4], bytes((1, 2, 3, 255)))

    def test_replace_rejects_a_chain_of_the_wrong_length(self):
        data = build_save(8, 8, "id", bytes(mip_chain_size(8)))
        with self.assertRaises(CanvasSaveError):
            replace_pixels(data, b"\x00\x00")

    def test_commit_backs_up_the_file_and_writes_the_picture(self):
        entity = "22222222-2222-2222-2222-222222222222"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / entity
            path.write_bytes(build_save(8, 8, entity, bytes(mip_chain_size(8))))
            image = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
            image.putpixel((0, 0), (255, 0, 0, 255))
            _info, _level0, chain = render_injection(path, image, flip=False)
            backup = commit_save(path, chain)
            original = backup.read_bytes()
            written = path.read_bytes()
            info = read_save(original)
            self.assertEqual(written[:info.pixel_offset], original[:info.pixel_offset])
            end = info.pixel_offset + info.pixel_length
            self.assertEqual(written[end:], original[end:])
            self.assertEqual(read_save(written).entity_id, entity)
            self.assertEqual(read_save(written).pixels[:4], bytes((255, 0, 0, 255)))
            listed = list_saves(folder, 8)
            self.assertEqual([item[0] for item in listed], [path])
            self.assertEqual(list_saves(folder, 32), [])

    @unittest.skipUnless(REAL_EMPTY.is_file(), "game save not on this machine")
    def test_real_empty_save_matches_the_wrapper(self):
        raw = REAL_EMPTY.read_bytes()
        info = read_save(raw)
        self.assertEqual((info.width, info.height), (128, 128))
        self.assertEqual(info.entity_id, REAL_EMPTY.name)
        self.assertEqual(info.pixels, bytes(len(info.pixels)))
        self.assertEqual(build_save(128, 128, REAL_EMPTY.name, info.pixels), raw)


class LatestSaveTests(unittest.TestCase):
    def _make(self, folder, name, size, mtime):
        path = Path(folder) / name
        path.write_bytes(build_save(size, size, name, bytes(mip_chain_size(size))))
        import os
        os.utime(path, (mtime, mtime))
        return path

    def test_latest_is_the_newest_save_of_that_size_and_skips_extras(self):
        with tempfile.TemporaryDirectory() as folder:
            old = self._make(folder, "aaaa", 8, 1000)
            new = self._make(folder, "bbbb", 8, 3000)
            self._make(folder, "cccc", 4, 5000)
            self._make(folder, "bbbb.bak", 8, 9000)
            self._make(folder, "bbbb.original", 8, 9500)
            found = latest_save(folder, 8)
            self.assertEqual(found[0], new)
            self.assertNotEqual(found[0], old)
            self.assertIsNone(latest_save(folder, 16))

    def test_backup_never_replaces_an_earlier_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._make(folder, "dddd", 8, 1000)
            first = commit_save(path, bytes(mip_chain_size(8)))
            second = commit_save(path, bytes(mip_chain_size(8)))
            self.assertNotEqual(first, second)
            self.assertTrue(first.is_file())
            self.assertTrue(second.is_file())


class DrawPixelFolderTests(unittest.TestCase):
    def test_accepts_the_folder_its_parents_and_quotes(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "Primoria" / "AppData" / "DrawPixel"
            target.mkdir(parents=True)
            self.assertEqual(resolve_drawpixel_dir(str(target)), target)
            self.assertEqual(resolve_drawpixel_dir('"{}"'.format(target)), target)
            self.assertEqual(resolve_drawpixel_dir(str(target.parent)), target)
            self.assertEqual(resolve_drawpixel_dir(str(target.parent.parent)), target)
            self.assertIsNone(resolve_drawpixel_dir(str(Path(root) / "missing")))
            self.assertIsNone(resolve_drawpixel_dir(root))

    def test_prompt_asks_again_until_the_folder_exists(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "DrawPixel"
            target.mkdir()
            answers = iter([str(Path(root) / "nope"), str(target)])
            with patch("drawbot.cli.ask", side_effect=lambda _text: next(answers)), \
                    patch("drawbot.cli.say"):
                self.assertEqual(ask_drawpixel_dir(), target)


class RunInjectTests(unittest.TestCase):
    def test_injects_into_the_latest_save_and_prints_the_game_steps(self):
        import os
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "DrawPixel"
            folder.mkdir()
            older = folder / "older"
            newer = folder / "newer"
            for path, when in ((older, 1000), (newer, 3000)):
                path.write_bytes(build_save(8, 8, path.name, bytes(mip_chain_size(8))))
                os.utime(path, (when, when))
            picture = Path(root) / "drawing.png"
            Image.new("RGBA", (8, 8), (10, 20, 30, 255)).save(picture)
            said = []
            with patch("drawbot.cli.ask", side_effect=["{}".format(folder), "", ""]), \
                    patch("drawbot.cli.say", side_effect=lambda kind, text, **kw: said.append(text)), \
                    patch("drawbot.cli.IMAGE_PATH", str(picture)), \
                    patch("drawbot.cli.PREVIEW_DIR", str(Path(root) / "preview")):
                run_inject(8)
            self.assertEqual(read_save(newer.read_bytes()).pixels[:4], bytes((10, 20, 30, 255)))
            self.assertEqual(read_save(older.read_bytes()).pixels[:4], bytes(4))
            joined = "\n".join(str(item) for item in said)
            self.assertIn("close the canvas", joined.lower())
            self.assertIn("press save", joined.lower())


class ImageModeTests(unittest.TestCase):
    def test_four_and_inject_select_the_save_mode(self):
        self.assertEqual(parse_image_mode("4"), "inject")
        self.assertEqual(parse_image_mode("Inject"), "inject")
        self.assertEqual(parse_image_mode(""), "oklab")
        self.assertIsNone(parse_image_mode("5"))

    def test_four_point_five_selects_smooth_inject(self):
        self.assertEqual(parse_image_mode("4.5"), "inject45")

    def test_smooth_fit_blends_edges_and_fills_the_canvas(self):
        from drawbot.canvas_save import fit_image
        wide = Image.new("RGBA", (32, 16), (0, 0, 0, 255))
        wide.paste((255, 255, 255, 255), (16, 0, 32, 16))
        out = fit_image(wide, 8, flip=False, smooth=True)
        self.assertEqual(len(out), 8 * 8 * 4)
        self.assertTrue(all(out[i] == 255 for i in range(3, len(out), 4)))
        row = [out[x * 4] for x in range(8)]
        self.assertTrue(any(0 < value < 255 for value in row))

    def test_prompt_returns_inject(self):
        with patch("drawbot.cli.ask", return_value="4"), patch("drawbot.cli.say"):
            self.assertEqual(ask_image_mode(), "inject")
