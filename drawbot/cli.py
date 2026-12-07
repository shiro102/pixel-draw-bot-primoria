"""Prompts and the run order: palette, image, canvas corners, then paint."""
import time
from types import SimpleNamespace

from PIL import ImageGrab

from drawbot.config import (
    COLORS,
    DEFAULT_GRID,
    DEFAULT_SCREEN,
    GRID_OPTIONS,
    IMAGE_PATH,
    PALETTE_FILE,
    PREVIEW_PATH,
    SCREEN_OPTIONS,
    SKIP_BACKGROUND,
    ideal_square_step,
    step_near_ideal,
    use_screen,
)
from drawbot.console import ask, say
from drawbot.corners import grab_region, snap_corners
from drawbot.i18n import choose_language, fold, means_auto, means_manual_paint, means_remark, means_skip, t
from drawbot.image_prep import group_pixels_by_color, prepare_image, save_preview
from drawbot.painter import draw_pixels
from drawbot.palette import calibrate_palette, load_palette_colors, locate_palette_box
from drawbot.platform import capture_position, compute_grid_steps, pg, virtual_screen_bounds


def ask_screen():
    """Ask which game-window size to use before any capture starts."""
    say("step", t("choose_screen"), gap=True)
    for index, (width, height) in enumerate(SCREEN_OPTIONS, start=1):
        marker = t("usual") if (width, height) == DEFAULT_SCREEN else ""
        say("hint", t("screen_option", index=index, width=width, height=height, marker=marker))

    while True:
        choice = fold(ask(t(
            "ask_screen",
            count=len(SCREEN_OPTIONS),
            width=DEFAULT_SCREEN[0],
            height=DEFAULT_SCREEN[1],
        )))
        if choice == "":
            use_screen(*DEFAULT_SCREEN)
            return DEFAULT_SCREEN

        picked = None
        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= len(SCREEN_OPTIONS):
                picked = SCREEN_OPTIONS[number - 1]
            else:
                for option in SCREEN_OPTIONS:
                    if number in option:
                        picked = option
                        break
        elif "x" in choice or "by" in choice or "nhan" in choice:
            parts = choice.replace("by", "x").replace("nhan", "x").split("x")
            if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip().isdigit():
                pair = (int(parts[0]), int(parts[1]))
                if pair in SCREEN_OPTIONS:
                    picked = pair

        if picked:
            use_screen(*picked)
            return picked

        sizes = ", ".join(
            t("size_pair", width=width, height=height) for width, height in SCREEN_OPTIONS
        )
        say("warn", t("warn_screen", count=len(SCREEN_OPTIONS), sizes=sizes))


def ask_grid():
    """
    Ask which canvas size to use before any image work starts.
    Accepts a menu number (1-4) or a size (16, 32, 64, 128).
    """
    say("step", t("choose_canvas"), gap=True)
    for index, size in enumerate(GRID_OPTIONS, start=1):
        marker = t("usual") if size == DEFAULT_GRID else ""
        say("hint", t("canvas_option", index=index, size=size, marker=marker))

    while True:
        choice = fold(ask(t("ask_grid", count=len(GRID_OPTIONS), default=DEFAULT_GRID)))
        if choice == "":
            return DEFAULT_GRID

        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= len(GRID_OPTIONS):
                return GRID_OPTIONS[number - 1]
            if number in GRID_OPTIONS:
                return number

        sizes = ", ".join(str(size) for size in GRID_OPTIONS)
        say("warn", t("warn_grid", count=len(GRID_OPTIONS), sizes=sizes))


def _park_for_shot(box, bounds):
    """Move the pointer off the photo so it is not read as a canvas edge."""
    left, top, right, _bottom = box
    vx0, vy0, vx1, vy1 = bounds
    x = left - 40
    if x <= vx0:
        x = right + 40
    x = min(max(x, vx0), max(vx0, vx1 - 1))
    y = min(max(top + 20, vy0), max(vy0, vy1 - 1))
    pg.moveTo(x, y)
    time.sleep(0.12)


def _grab_canvas(box, bounds):
    left, top, right, bottom = box
    width = max(1, right - left)
    height = max(1, bottom - top)
    _park_for_shot(box, bounds)
    shot = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True).convert("RGB")
    return shot, (left, top), shot.width / width, shot.height / height


def _snap_from_screen(top_left, bottom_right, grid):
    """Photograph the hovered squares and snap them. One wider photo if the edge is cut off."""
    bounds = virtual_screen_bounds()
    result = None
    for wider in (False, True):
        box = grab_region(top_left, bottom_right, bounds, wider=wider)
        image, origin, scale_x, scale_y = _grab_canvas(box, bounds)
        result = snap_corners(
            image,
            top_left,
            bottom_right,
            grid,
            origin,
            scale_x,
            scale_y,
        )
        if result["ok"] or result["reason"] != "bounds" or wider:
            return result
    return result


def _point(pair):
    return SimpleNamespace(x=pair[0], y=pair[1])


def _snap_moved(hovered_top, hovered_bottom, snapped_top, snapped_bottom, step_x, step_y):
    """True when the snap moved a corner more than half a square from where you hovered."""
    slack = min(step_x, step_y) / 2
    pairs = (
        (hovered_top.x, hovered_top.y, snapped_top.x, snapped_top.y),
        (hovered_bottom.x, hovered_bottom.y, snapped_bottom.x, snapped_bottom.y),
    )
    for hx, hy, sx, sy in pairs:
        if abs(hx - sx) > slack or abs(hy - sy) > slack:
            return True
    return False


def _report_measured_step(step_x, step_y, grid):
    """Print measured step, ideal reference at 110%, and whether each check passed."""
    ideal = ideal_square_step(grid)
    say(
        "ok",
        t("square_step", step_x=step_x, step_y=step_y, ideal=ideal),
        gap=True,
    )
    if abs(step_x - step_y) <= min(step_x, step_y) / 2:
        say("ok", t("squares_match"))
    else:
        say("warn", t("squares_unequal"))
    if step_near_ideal(step_x, step_y, ideal):
        say("ok", t("square_step_ideal_ok"))
    else:
        say("warn", t("square_step_ideal_off"))


def _raw_steps(top_left, bottom_right, grid):
    """Step sizes for the hovered points when those points already form a square."""
    step_x, step_y = compute_grid_steps(top_left, bottom_right, grid)
    span_x = abs(bottom_right.x - top_left.x)
    span_y = abs(bottom_right.y - top_left.y)
    if step_x > 0 and step_y > 0 and abs(span_x - span_y) <= min(step_x, step_y) / 2:
        return step_x, step_y
    return None


def ask_paint_mode():
    """Return True when the program should click each color itself."""
    say("step", t("choose_paint"), gap=True)
    say("hint", t("paint_auto"))
    say("hint", t("paint_manual"))
    while True:
        choice = ask(t("ask_paint"))
        if means_auto(choice):
            return True
        if means_manual_paint(choice):
            return False
        say("warn", t("ask_paint"))


def main():
    choose_language()
    width, height = ask_screen()
    say("ok", t("using_screen", width=width, height=height), gap=True)
    say("hint", t("hint_scale"), gap=True)
    say("hint", t("hint_saved", path=PALETTE_FILE))
    say("hint", t("hint_saved_wrong", path=PALETTE_FILE))
    grid = ask_grid()
    say("ok", t("using_canvas", grid=grid), gap=True)

    palette = load_palette_colors()
    palette_box = None
    if palette:
        say("ok", t("loaded_colors", count=len(palette)), gap=True)
        say("hint", t("hint_saved_wrong", path=PALETTE_FILE))
    else:
        palette_result = calibrate_palette()
        if palette_result:
            palette, palette_box = palette_result

    say("step", t("preparing"), gap=True)
    # Match the full-frame, palette-aware reference preview settings.
    quantized_rgb, alpha_mask = prepare_image(
        IMAGE_PATH,
        grid=grid,
        colors=len(palette) if palette else COLORS,
        palette=palette,
        tone_strength=1.0,
        remove_edge_white=False,
    )
    save_preview(quantized_rgb, alpha_mask, output_path=PREVIEW_PATH, scale=20)

    groups = group_pixels_by_color(
        quantized_rgb,
        alpha_mask,
        skip_background=SKIP_BACKGROUND
    )

    total_pixels = sum(len(v) for v in groups.values())
    say("ok", t("colors_to_paint", count=len(groups)), gap=True)
    say("ok", t("squares_to_click", count=total_pixels))

    while True:
        say("step", t("mark_canvas"), gap=True)
        say("hint", t("hint_scale_best"))
        hovered_top = capture_position(t("hover_top_left"))
        hovered_bottom = capture_position(t("hover_bottom_right"))
        result = _snap_from_screen(hovered_top, hovered_bottom, grid)
        if result["ok"]:
            top_left = _point(result["top_left"])
            bottom_right = _point(result["bottom_right"])
            step_x = result["step_x"]
            step_y = result["step_y"]
            # If the measured step is within tolerance of the known ideal, snap
            # it to the exact ideal value.  A sub-pixel error (e.g. 5.9 vs 6.0)
            # accumulates over 128 columns and causes visible vertical drift.
            if step_near_ideal(step_x, step_y, grid=grid):
                ideal = ideal_square_step(grid=grid)
                step_x = step_y = ideal
            pg.moveTo(round(top_left.x), round(top_left.y))
            adjusted = _snap_moved(
                hovered_top, hovered_bottom, top_left, bottom_right, step_x, step_y
            )
            if adjusted:
                say("warn", t("corners_adjusted"), gap=True)
                say("hint", t("hint_corners_adjusted"))
            _report_measured_step(step_x, step_y, grid)
            if adjusted and means_remark(ask(t("ask_corner_continue"))):
                continue
            break
        if result["reason"] == "square":
            say("warn", t("squares_unequal"))
            say("hint", t("hint_mark_again"))
            continue
        if result["reason"] == "grid":
            say("warn", t("canvas_grid_mismatch", grid=grid))
        else:
            say("warn", t("canvas_edge_missing"))
        if not means_skip(ask(t("ask_corner_skip"))):
            continue
        matched = _raw_steps(hovered_top, hovered_bottom, grid)
        if matched is None:
            say("warn", t("squares_unequal"))
            say("hint", t("hint_mark_again"))
            continue
        step_x, step_y = matched
        _report_measured_step(step_x, step_y, grid)
        break

    if ask_paint_mode():
        if palette_box is None and palette:
            palette_box = locate_palette_box()
        elif palette_box is None:
            palette_result = calibrate_palette()
            if palette_result:
                palette, palette_box = palette_result
        if palette_box is None:
            say("hint", t("hint_table_unset"))
    else:
        palette_box = None
        say("hint", t("hint_click_yourself"))

    ask(t("ask_start"))
    draw_pixels(
        groups,
        top_left,
        step_x,
        step_y,
        palette_box=palette_box,
        palette_colors=palette,
    )

    say("ok", t("painting_finished"), gap=True)
