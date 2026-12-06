"""Click each quantized pixel onto the game canvas."""
import time

from drawbot.config import COLOR_SELECT_TIME, SWATCH_CLICK_DELAY
from drawbot.console import ask, say
from drawbot.palette import palette_center, reveal_swatch
from drawbot.platform import pg


def draw_pixels(groups, top_left, step_x, step_y, palette_box=None, palette_colors=None):
    # Sort colors by number of pixels, largest first
    sorted_groups = sorted(groups.items(), key=lambda item: len(item[1]), reverse=True)
    first_swatch = True
    if palette_box:
        # The console has focus after Enter. Click the picker so the drag hits the game.
        center_x, center_y = palette_center(palette_box)
        pg.click(center_x, center_y)
        time.sleep(0.2)

    for color, pixels in sorted_groups:
        hex_color = "#{:02X}{:02X}{:02X}".format(*color)
        say("draw", hex_color, gap=True, rgb=color)
        say("draw", f"{len(pixels)} squares", rgb=color)

        swatch_pos = reveal_swatch(palette_box, color, palette_colors) if palette_box else None
        if swatch_pos:
            swatch_x, swatch_y = swatch_pos
            say("step", "Clicking that color in the palette.")
            pg.click(swatch_x, swatch_y)
            # The first color's click can also focus the game, so click that swatch once more.
            # A color chosen by hand still uses that first turn.
            if first_swatch:
                time.sleep(0.15)
                pg.click(swatch_x, swatch_y)
            time.sleep(SWATCH_CLICK_DELAY)
        else:
            if palette_box:
                say("warn", "The program cannot choose this color. Please choose it manually.")
            ask(f"Select this color in the game, then press Enter. Painting starts {COLOR_SELECT_TIME} seconds later.")
            for i in range(COLOR_SELECT_TIME, 0, -1):
                say("wait", f"Painting starts in {i}...")
                time.sleep(1)

        first_swatch = False

        for x, y in pixels:
            screen_x = round(top_left.x + x * step_x)
            screen_y = round(top_left.y + y * step_y)
            pg.click(screen_x, screen_y)

        say("ok", "Finished this color.")
