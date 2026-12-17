"""Prompts and the run order: palette, image, canvas corners, then paint."""
from pathlib import Path

from PIL import Image

from drawbot.canvas_save import (
    CanvasSaveError,
    DRAWPIXEL_DIR,
    latest_save,
    render_injection,
    resolve_drawpixel_dir,
    commit_save,
    write_preview,
    fit_image,
)
from drawbot.config import (
    DEFAULT_IMAGE_MODE,
    DEFAULT_GRID,
    DEFAULT_SCREEN,
    GRID_OPTIONS,
    IMAGE_MODES,
    IMAGE_PATH,
    PALETTE_FILE,
    PREVIEW_DIR,
    PREVIEW_PATH,
    SCREEN_OPTIONS,
    SKIP_BACKGROUND,
    chosen_screen,
    use_screen,
)
from drawbot.console import ask, say
from drawbot.i18n import choose_language, fold, means_auto, means_manual_paint, means_no, means_yes, t
from drawbot.image_prep import group_pixels_by_color, prepare_image, save_preview
from drawbot.painter import PaintingStopped, draw_pixels, paint_alignment_rows, save_paint_audit
from drawbot.palette import calibrate_palette, load_palette_colors, locate_palette_box
from drawbot.overlay import hide_canvas_box, show_canvas_box
from drawbot.saved_positions import (
    SAVED_POSITIONS_FILE,
    as_point,
    load_drawpixel_dir,
    load_positions,
    save_drawpixel_dir,
    save_positions,
)
from drawbot.platform import capture_position, grid_from_canvas_corners


def ask_screen():
    """Ask which game-window size to use before any capture starts."""
    say("step", t("choose_screen"), gap=True)
    for index, (width, height) in enumerate(SCREEN_OPTIONS, start=1):
        marker = t("usual") if (width, height) == DEFAULT_SCREEN else ""
        say("option", t("screen_option", index=index, width=width, height=height, marker=marker))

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


def ask_use_saved_positions():
    """Show positions saved last time. Return them if the user wants them, else None."""
    saved = load_positions()
    if not saved:
        return None
    width, height = saved["screen"]
    say("step", t("saved_found"), gap=True)
    say("hint", t("saved_screen", width=width, height=height))
    say("hint", t("saved_top_left", x=saved["top_left"][0], y=saved["top_left"][1]))
    say("hint", t("saved_bottom_right", x=saved["bottom_right"][0], y=saved["bottom_right"][1]))
    if saved["palette_box"]:
        left, top, right, bottom = saved["palette_box"]
        say("hint", t("saved_palette", left=left, top=top, right=right, bottom=bottom))
    else:
        say("hint", t("saved_palette_none"))
    while True:
        choice = ask(t("ask_use_saved"))
        if means_yes(choice):
            return saved
        if means_no(choice):
            return None
        say("warn", t("ask_use_saved"))


def ask_grid():
    """
    Ask which canvas size to use before any image work starts.
    Accepts a menu number (1-4) or a size (16, 32, 64, 128).
    """
    say("step", t("choose_canvas"), gap=True)
    for index, size in enumerate(GRID_OPTIONS, start=1):
        marker = t("usual") if size == DEFAULT_GRID else ""
        say("option", t("canvas_option", index=index, size=size, marker=marker))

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



def _report_measured_step(step_x, step_y):
    """Print the measured square width and height."""
    say("ok", t("square_step", step_x=step_x, step_y=step_y), gap=True)


def _squares_match(top_left, bottom_right, step_x, step_y):
    """True when the marked corners form a square grid."""
    span_x = abs(bottom_right.x - top_left.x)
    span_y = abs(bottom_right.y - top_left.y)
    return (bottom_right.x > top_left.x and bottom_right.y > top_left.y
            and step_x > 0 and step_y > 0
            and abs(span_x - span_y) <= min(step_x, step_y) / 2)


def _canvas_box_accepted():
    """True when the red outline lines up with the canvas."""
    while True:
        choice = ask(t("ask_box_ok"))
        if means_yes(choice):
            return True
        if means_no(choice):
            say("hint", t("rows_mark_again"))
            return False
        say("warn", t("ask_box_ok"))


def _rows_are_filled(top_left, step_x, step_y, grid, palette_box, palette):
    """Paint the first two rows and two columns black, then ask whether every cell filled."""
    say("step", t("check_rows"), gap=True)
    selected = paint_alignment_rows(
        top_left, step_x, step_y, grid,
        palette_box=palette_box,
        palette_colors=palette,
    )
    if not selected:
        say("warn", t("cannot_choose"))
        ask(t("select_black"))
        paint_alignment_rows(top_left, step_x, step_y, grid)
    while True:
        choice = ask(t("ask_rows_filled"))
        if means_yes(choice):
            return True
        if means_no(choice):
            say("hint", t("rows_mark_again"))
            return False
        say("warn", t("ask_rows_filled"))



def ask_paint_mode():
    """Return True when the program should click each color itself."""
    say("step", t("choose_paint"), gap=True)
    say("option", t("paint_auto"))
    say("option", t("paint_manual"))
    while True:
        choice = ask(t("ask_paint"))
        if means_auto(choice):
            return True
        if means_manual_paint(choice):
            return False
        say("warn", t("ask_paint"))


def mode_preview_path(mode):
    """Where the comparison preview for one processing mode is written."""
    return f"{PREVIEW_DIR}/preview_{mode}.png"


def prepare_mode_previews(grid, palette):
    """Write one preview per mode so the choice can be made by looking at them."""
    say("step", t("preparing_previews"), gap=True)
    prepared = {}
    for mode in IMAGE_MODES:
        quantized_rgb, alpha_mask = prepare_image(
            IMAGE_PATH,
            grid=grid,
            colors=len(palette),
            palette=palette,
            mode=mode,
            remove_edge_white=False,
        )
        save_preview(
            quantized_rgb,
            alpha_mask,
            output_path=mode_preview_path(mode),
            scale=20,
            skip_background=SKIP_BACKGROUND,
        )
        prepared[mode] = (quantized_rgb, alpha_mask)
    write_inject_preview(grid)
    return prepared


def write_inject_preview(grid):
    """Write the preview that mode 4 would produce. Returns False if it can't be made."""
    try:
        with Image.open(IMAGE_PATH) as image:
            image.load()
            level0 = fit_image(image, grid, flip=True, smooth=True)
        write_preview(level0, grid, mode_preview_path("inject"), flip=True, scale=20)
    except (OSError, ValueError):
        return False
    return True


def parse_image_mode(choice):
    """Return oklab, adaptive, rgb, or inject. Unknown answers return None."""
    choice = fold(choice)
    if not choice:
        return DEFAULT_IMAGE_MODE
    if choice in ("0", "dark", "dark mode", "toi"):
        return "dark"
    if choice in ("1", "oklab"):
        return "oklab"
    if choice in ("2", "adaptive", "adaptive diffusion"):
        return "adaptive"
    if choice in ("3", "rgb", "enhanced rgb", "rgb enhanced"):
        return "rgb"
    if choice in ("4", "inject"):
        return "inject"
    return None


def ask_image_mode():
    """Choose direct OKLab, adaptive diffusion, Enhanced RGB, or save inject."""
    say("step", t("choose_image_mode"), gap=True)
    say("hint", t("previews_ready", path=f"{PREVIEW_DIR}/"))
    say("option", t("image_mode_dark", path=mode_preview_path("dark")))
    say("option", t("image_mode_oklab", path=mode_preview_path("oklab")))
    say("option", t("image_mode_adaptive", path=mode_preview_path("adaptive")))
    say("option", t("image_mode_rgb", path=mode_preview_path("rgb")))
    say("option", t("image_mode_inject", path=mode_preview_path("inject")))
    while True:
        mode = parse_image_mode(ask(t("ask_image_mode", default=DEFAULT_IMAGE_MODE)))
        if mode:
            return mode
        say("warn", t("warn_image_mode"))


def ask_drawpixel_dir():
    """Ask for the DrawPixel folder until a real one is typed. Enter uses the default."""
    say("step", t("inject_step_folder"), gap=True)
    say("hint", t("inject_folder_hint", path=DRAWPIXEL_DIR))
    remembered = load_drawpixel_dir()
    if remembered and not resolve_drawpixel_dir(remembered):
        remembered = None
    while True:
        if remembered:
            answer = ask(t("ask_inject_dir_saved", default=remembered))
        else:
            answer = ask(t("ask_inject_dir"))
        if not answer and remembered:
            answer = remembered
        if not answer:
            continue
        folder = resolve_drawpixel_dir(answer)
        if folder:
            save_drawpixel_dir(folder)
            return folder
        say("warn", t("inject_no_folder", path=answer))


def run_inject(grid):
    """Write images/drawing.png into the newest drawing of this grid size.

    The picture is cropped square and shrunk with Lanczos, the way
    inject_drawpixel.py does it.
    """
    say("step", t("inject_overview"), gap=True)
    for key in ("inject_s1", "inject_s2", "inject_s3", "inject_s4", "inject_s5"):
        say("hint", t(key))

    folder = ask_drawpixel_dir()
    image_path = Path(IMAGE_PATH)
    if not image_path.is_file():
        say("warn", t("inject_missing_image", path=IMAGE_PATH))
        return
    latest = latest_save(folder, grid)
    if latest is None:
        say("warn", t("inject_none", grid=grid, path=str(folder)))
        return
    save_path = latest[0]
    say("ok", t("inject_latest", name=save_path.name, path=str(folder)), gap=True)

    preview = Path(mode_preview_path("inject"))
    try:
        image = Image.open(image_path)
        image.load()
        info, level0, chain = render_injection(save_path, image, flip=True, smooth=True)
        write_preview(level0, info.width, preview, flip=True, scale=20)
    except (CanvasSaveError, OSError) as exc:
        say("problem", t("inject_bad_file", reason=exc))
        return

    say("ok", t("inject_preview", path=preview))
    if means_no(ask(t("ask_inject_confirm"))):
        say("ok", t("inject_cancelled"))
        return
    if means_no(ask(t("ask_inject_flip"))):
        try:
            info, level0, chain = render_injection(save_path, image, flip=False, smooth=True)
            write_preview(level0, info.width, preview, flip=False, scale=20)
        except (CanvasSaveError, OSError) as exc:
            say("problem", t("inject_bad_file", reason=exc))
            return
        say("ok", t("inject_preview", path=preview))
    try:
        backup = commit_save(save_path, chain)
    except (CanvasSaveError, OSError) as exc:
        say("problem", t("inject_bad_file", reason=exc))
        return
    say("ok", t("inject_written", path=save_path.name, backup=backup.name), gap=True)
    say("step", t("inject_now"), gap=True)
    for key in ("inject_s3", "inject_s4", "inject_s5"):
        say("hint", t(key))
    say("hint", t("inject_local_note"))


def ask_what_next():
    """After a run: return 'again', 'new' or 'exit'."""
    say("step", t("what_next"), gap=True)
    say("option", t("next_again"))
    say("option", t("next_new"))
    say("option", t("next_exit"))
    while True:
        choice = fold(ask(t("ask_next")))
        if choice in ("1", "again", "same"):
            return "again"
        if choice in ("2", "new", "new session"):
            return "new"
        if choice in ("3", "exit", "quit", "q"):
            return "exit"
        say("warn", t("ask_next"))


def main():
    choose_language()
    while True:
        if not _session():
            return


def _session():
    """One full session. Returns True to start a new session, False to exit."""
    saved = ask_use_saved_positions()
    if saved:
        width, height = saved["screen"]
        use_screen(width, height)
    else:
        width, height = ask_screen()
    say("ok", t("using_screen", width=width, height=height), gap=True)
    say("warn", t("hint_scale"))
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

    if not palette:
        say("warn", t("palette_required"))
        return False

    prepared = prepare_mode_previews(grid, palette)
    mode = ask_image_mode()
    say("ok", t("using_image_mode", mode={
        "dark": "Dark mode",
        "oklab": "OKLab",
        "adaptive": "Adaptive Diffusion",
        "rgb": "Enhanced RGB",
        "inject": t("inject_mode_name"),
    }[mode]))
    cal = {}
    first = True
    while True:
        if not first:
            prepared = prepare_mode_previews(grid, palette)
        first = False
        _paint_once(mode, grid, palette, palette_box, saved, prepared, cal)
        palette_box = cal.get("palette_box", palette_box)
        choice = ask_what_next()
        if choice != "again":
            return choice == "new"


def _paint_once(mode, grid, palette, palette_box, saved, prepared, cal):
    """Prepare, calibrate (first time only) and paint one picture."""
    if mode == "inject":
        run_inject(grid)
        return
    quantized_rgb, alpha_mask = prepared[mode]
    save_preview(quantized_rgb, alpha_mask, output_path=PREVIEW_PATH, scale=20, skip_background=SKIP_BACKGROUND)

    groups = group_pixels_by_color(
        quantized_rgb,
        alpha_mask,
        skip_background=SKIP_BACKGROUND
    )

    total_pixels = sum(len(v) for v in groups.values())
    say("ok", t("colors_to_paint", count=len(groups)), gap=True)
    say("ok", t("squares_to_click", count=total_pixels))

    if not cal:
        result = _calibrate(grid, palette, palette_box, saved)
        if result is None:
            return
        cal.update(result)
    top_left, step_x, step_y = cal["top_left"], cal["step_x"], cal["step_y"]
    palette_box = cal["palette_box"]
    show_canvas_box(*cal["corners"])

    say("hint", t("hint_esc_stop"))
    ask(t("ask_start"))
    hide_canvas_box()
    try:
        draw_pixels(
            groups,
            top_left,
            step_x,
            step_y,
            palette_box=palette_box,
            palette_colors=palette,
        )
    except PaintingStopped as exc:
        say("warn", t("painting_stopped"), gap=True)
        if str(exc):
            say("warn", str(exc))
        return

    try:
        save_paint_audit(groups, top_left, step_x, step_y, grid)
    except Exception as exc:
        say("warn", f"Could not save canvas audit: {exc}")

    say("ok", t("painting_finished"), gap=True)


def _calibrate(grid, palette, palette_box, saved):
    """Mark the canvas and palette. Returns the settings dict, or None if it can't go on."""
    if saved:
        corner_top_left = as_point(saved["top_left"])
        corner_bottom_right = as_point(saved["bottom_right"])
        top_left, step_x, step_y = grid_from_canvas_corners(
            corner_top_left, corner_bottom_right, grid,
        )
        _report_measured_step(step_x, step_y)
        if palette_box is None:
            palette_box = saved["palette_box"]

    while not saved:
        say("step", t("mark_canvas"), gap=True)
        say("hint", t("hint_scale_best"))
        corner_top_left = capture_position(t("hover_top_left"), keep_box=True)
        corner_bottom_right = capture_position(t("hover_bottom_right"), keep_box=True)

        top_left, step_x, step_y = grid_from_canvas_corners(
            corner_top_left, corner_bottom_right, grid,
        )
        show_canvas_box(corner_top_left, corner_bottom_right)
        _report_measured_step(step_x, step_y)
        if not _squares_match(corner_top_left, corner_bottom_right, step_x, step_y):
            say("warn", t("squares_unequal"))
            say("hint", t("hint_mark_again"))
            continue
        say("ok", t("squares_match"))
        if not _canvas_box_accepted():
            continue
        if palette_box is None:
            palette_box = locate_palette_box()
        if _rows_are_filled(top_left, step_x, step_y, grid, palette_box, palette):
            break

    def remember():
        if save_positions(chosen_screen(), corner_top_left, corner_bottom_right, palette_box):
            say("ok", t("saved_written", path=SAVED_POSITIONS_FILE))

    remember()

    if ask_paint_mode():
        if palette_box is None and palette:
            palette_box = locate_palette_box()
            if palette_box is not None:
                remember()
        elif palette_box is None:
            hide_canvas_box()
            say("warn", "No palette was loaded for this preview. Restart with a calibrated palette for automatic color selection.")
            return None
        if palette_box is None:
            say("hint", t("hint_table_unset"))
    else:
        palette_box = None
        say("hint", t("hint_click_yourself"))

    return {
        "top_left": top_left, "step_x": step_x, "step_y": step_y,
        "corners": (corner_top_left, corner_bottom_right),
        "palette_box": palette_box,
    }
