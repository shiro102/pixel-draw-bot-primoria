"""Prompts and the run order: palette, image, canvas corners, then paint."""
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
    use_screen,
)
from drawbot.console import ask, say
from drawbot.image_prep import group_pixels_by_color, prepare_image, save_preview
from drawbot.painter import draw_pixels
from drawbot.palette import calibrate_palette, load_palette_colors, locate_palette_box
from drawbot.platform import capture_position, compute_grid_steps


def ask_screen():
    """Ask which game-window size to use before any capture starts."""
    say("step", "Choose your screen size.", gap=True)
    for index, (width, height) in enumerate(SCREEN_OPTIONS, start=1):
        marker = " (usual)" if (width, height) == DEFAULT_SCREEN else ""
        say("hint", f"{index}. {width} by {height}{marker}")

    while True:
        choice = ask(
            f"Type 1-{len(SCREEN_OPTIONS)}, or press Enter for {DEFAULT_SCREEN[0]} by {DEFAULT_SCREEN[1]}."
        ).lower().replace("×", "x")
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
        elif "x" in choice or "by" in choice:
            parts = choice.replace("by", "x").split("x")
            if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip().isdigit():
                pair = (int(parts[0]), int(parts[1]))
                if pair in SCREEN_OPTIONS:
                    picked = pair

        if picked:
            use_screen(*picked)
            return picked

        sizes = ", ".join(f"{width} by {height}" for width, height in SCREEN_OPTIONS)
        say("warn", f"Please type 1-{len(SCREEN_OPTIONS)}, or one of: {sizes}.")


def ask_grid():
    """
    Ask which canvas size to use before any image work starts.
    Accepts a menu number (1-4) or a size (16, 32, 64, 128).
    """
    say("step", "Choose the canvas size.", gap=True)
    for index, size in enumerate(GRID_OPTIONS, start=1):
        marker = " (usual)" if size == DEFAULT_GRID else ""
        say("hint", f"{index}. {size} by {size}{marker}")

    while True:
        choice = ask(f"Type 1-{len(GRID_OPTIONS)} or a size, or press Enter for {DEFAULT_GRID}.").lower()
        if choice == "":
            return DEFAULT_GRID

        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= len(GRID_OPTIONS):
                return GRID_OPTIONS[number - 1]
            if number in GRID_OPTIONS:
                return number

        say("warn", f"Please type 1-{len(GRID_OPTIONS)}, or one of: {', '.join(str(s) for s in GRID_OPTIONS)}.")


def ask_paint_mode():
    """Return True when the program should click each color itself."""
    say("step", "How should each color be chosen?", gap=True)
    say("hint", "1. Automatic. The program clicks each color for you.")
    say("hint", "2. Manual. You click each color yourself.")
    while True:
        choice = ask("Press Enter for automatic, or type 2 for manual.").lower()
        if choice in ("", "1", "a", "auto", "automatic", "y", "yes"):
            return True
        if choice in ("2", "m", "manual", "n", "no"):
            return False
        say("warn", "Press Enter for automatic, or type 2 for manual.")


def main():
    width, height = ask_screen()
    say("ok", f"Using a {width} by {height} screen.", gap=True)
    say("hint", "Set the canvas height scale to 110% before you start.", gap=True)
    say("hint", f"Saved colors are in {PALETTE_FILE}.")
    say("hint", f"If those colors look wrong, delete {PALETTE_FILE} and run this again.")
    grid = ask_grid()
    say("ok", f"Using a {grid} by {grid} canvas.", gap=True)

    palette = load_palette_colors()
    palette_box = None
    if palette:
        say("ok", f"Loaded {len(palette)} saved colors. Skipping the color scan.", gap=True)
        say("hint", f"If those colors look wrong, delete {PALETTE_FILE} and run this again.")
    else:
        palette_result = calibrate_palette()
        if palette_result:
            palette, palette_box = palette_result

    say("step", "Preparing your picture...", gap=True)
    quantized_rgb, alpha_mask = prepare_image(IMAGE_PATH, grid, COLORS, palette=palette)
    save_preview(quantized_rgb, alpha_mask, output_path=PREVIEW_PATH, scale=20)

    groups = group_pixels_by_color(
        quantized_rgb,
        alpha_mask,
        skip_background=SKIP_BACKGROUND
    )

    total_pixels = sum(len(v) for v in groups.values())
    say("ok", f"{len(groups)} colors to paint.", gap=True)
    say("ok", f"{total_pixels} squares to click.")

    while True:
        say("step", "Mark the canvas.", gap=True)
        say("hint", "Set the canvas height scale to 110% for the best result.")
        top_left = capture_position(
            "Hover the center of the top-left square."
        )
        bottom_right = capture_position(
            "Hover the center of the bottom-right square."
        )

        step_x, step_y = compute_grid_steps(top_left, bottom_right, grid)
        say("ok", f"Each square is about {step_x:.1f} across and {step_y:.1f} down.", gap=True)
        span_x = abs(bottom_right.x - top_left.x)
        span_y = abs(bottom_right.y - top_left.y)
        # Half a square of slack. More than that walks off the row and skips lines.
        if step_x > 0 and step_y > 0 and abs(span_x - span_y) <= min(step_x, step_y) / 2:
            say("ok", "Square width and height match.")
            break
        say("warn", "The squares are not equal. Width and height must match, or some lines will be skipped.")
        say("hint", "Set the canvas height scale so the grid is square, then mark the two corners again.")

    if ask_paint_mode():
        if palette_box is None and palette:
            palette_box = locate_palette_box()
        elif palette_box is None:
            palette_result = calibrate_palette()
            if palette_result:
                palette, palette_box = palette_result
        if palette_box is None:
            say("hint", "The color table was not set, so you will click each color yourself.")
    else:
        palette_box = None
        say("hint", "You will click each color yourself.")

    ask("Click the game canvas, then press Enter to start painting.")
    draw_pixels(
        groups,
        top_left,
        step_x,
        step_y,
        palette_box=palette_box,
        palette_colors=palette,
    )

    say("ok", "Painting finished.", gap=True)
