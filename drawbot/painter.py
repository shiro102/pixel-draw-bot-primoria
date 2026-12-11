"""Click each quantized pixel onto the game canvas."""
import csv
import math
import time
from pathlib import Path

from PIL import ImageGrab

from drawbot.config import (COLOR_SELECT_TIME, SWATCH_CLICK_DELAY,
                            PAINT_AUDIT_PATH, PAINT_CAPTURE_PATH)
from drawbot.console import ask, say
from drawbot.i18n import t
from drawbot.palette import palette_center, reveal_swatch
from drawbot.platform import esc_pressed, pg


class PaintingStopped(Exception):
    """Raised when the user presses Escape during painting."""


def colors_in_paint_order(groups, palette_colors):
    """Return (color, pixels) pairs from the top of the picker list downward.

    A smaller palette index is painted first. The first copy of a repeated
    palette color supplies that index. Colors missing from the list follow
    the listed ones and keep their relative order from groups. A missing or
    empty palette keeps the groups order. Sorting is stable.
    """
    palette = list(palette_colors or ())
    order = {}
    for index, color in enumerate(palette):
        order.setdefault(tuple(color), index)
    # One past the last listed slot, so an unlisted color stays after every listed one.
    missing = len(palette)
    return sorted(groups.items(), key=lambda item: order.get(tuple(item[0]), missing))


def draw_pixels(groups, top_left, step_x, step_y, palette_box=None, palette_colors=None):
    if not math.isfinite(step_x) or not math.isfinite(step_y) or min(step_x, step_y) <= 0:
        raise ValueError("Invalid canvas step")
    if not groups:
        return
    if palette_box and (not palette_colors or not set(groups).issubset(set(map(tuple, palette_colors)))):
        raise PaintingStopped("Painting colors do not match the loaded palette.")
    sorted_groups = colors_in_paint_order(groups, palette_colors)
    first_swatch = True
    if palette_box:
        # The console has focus after Enter. Click the picker so the drag hits the game.
        center_x, center_y = palette_center(palette_box)
        pg.click(center_x, center_y)
        time.sleep(0.2)

    for color, pixels in sorted_groups:
        hex_color = "#{:02X}{:02X}{:02X}".format(*color)
        say("draw", hex_color, rgb=color, rule=True)
        say("draw", t("square_count", count=len(pixels)), rgb=color)

        if esc_pressed():
            raise PaintingStopped
        swatch_pos = reveal_swatch(palette_box, color, palette_colors) if palette_box else None
        if swatch_pos:
            swatch_x, swatch_y = swatch_pos
            say("step", t("clicking_swatch"), rule=False)
            pg.click(swatch_x, swatch_y)
            # The first color's click can also focus the game, so click that swatch once more.
            # A color chosen by hand still uses that first turn.
            if first_swatch:
                time.sleep(0.15)
                pg.click(swatch_x, swatch_y)
            time.sleep(SWATCH_CLICK_DELAY)
        else:
            if palette_box:
                say("warn", t("cannot_choose"))
            ask(t("select_color", seconds=COLOR_SELECT_TIME))
            for i in range(COLOR_SELECT_TIME, 0, -1):
                say("wait", t("painting_starts", i=i))
                time.sleep(1)

        first_swatch = False

        for x, y in pixels:
            if esc_pressed():
                raise PaintingStopped
            screen_x = round(top_left.x + x * step_x)
            screen_y = round(top_left.y + y * step_y)
            pg.click(screen_x, screen_y)

        say("ok", t("finished_color"))


def paint_alignment_rows(top_left, step_x, step_y, grid, palette_box=None, palette_colors=None):
    """Select black and click every cell in the first two rows and two columns.

    The corner where those rows and columns overlap is clicked once.
    Returns False when automatic color selection could not find black.
    The caller can then ask for black by hand and call this again with no palette.
    """
    black = (0, 0, 0)
    if palette_box:
        center_x, center_y = palette_center(palette_box)
        pg.click(center_x, center_y)
        time.sleep(0.2)
        swatch = reveal_swatch(palette_box, black, palette_colors)
        if not swatch:
            return False
        pg.click(swatch[0], swatch[1])
        time.sleep(SWATCH_CLICK_DELAY)
    band = min(2, grid)
    for y in range(band):
        for x in range(grid):
            if esc_pressed():
                raise PaintingStopped
            pg.click(round(top_left.x + x * step_x), round(top_left.y + y * step_y))
    for x in range(band):
        for y in range(band, grid):
            if esc_pressed():
                raise PaintingStopped
            pg.click(round(top_left.x + x * step_x), round(top_left.y + y * step_y))
    return True


def save_paint_audit(groups, top_left, step_x, step_y, grid):
    """Capture actual canvas pixels for diagnostics, not as proof of exact paint colors.

    The game may light, shade or texture the canvas. Keep measured screen RGB
    separate from requested palette RGB; never feed screen colors back automatically.
    """
    if not groups:
        return
    left = math.floor(top_left.x - step_x / 2)
    top = math.floor(top_left.y - step_y / 2)
    right = math.ceil(top_left.x + (grid - .5) * step_x)
    bottom = math.ceil(top_left.y + (grid - .5) * step_y)
    time.sleep(.3)
    shot = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True).convert("RGB")
    sx, sy = shot.width / (right - left), shot.height / (bottom - top)
    Path(PAINT_CAPTURE_PATH).parent.mkdir(parents=True, exist_ok=True)
    shot.save(PAINT_CAPTURE_PATH)
    Path(PAINT_AUDIT_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(PAINT_AUDIT_PATH, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x", "y", "expected_r", "expected_g", "expected_b", "screen_r", "screen_g", "screen_b"])
        for color, pixels in groups.items():
            for x, y in pixels:
                px = min(shot.width-1, max(0, round((top_left.x + x*step_x-left)*sx)))
                py = min(shot.height-1, max(0, round((top_left.y + y*step_y-top)*sy)))
                writer.writerow([x,y,*color,*shot.getpixel((px,py))])
    say("ok", f"Canvas audit saved: {PAINT_CAPTURE_PATH}, {PAINT_AUDIT_PATH}")
