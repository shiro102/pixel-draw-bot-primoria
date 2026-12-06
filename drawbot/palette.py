"""Photograph the in-game hex table, scroll it, and click the right swatch."""
import csv
import time

from PIL import ImageGrab

from drawbot.config import (
    MAX_SCROLL_STEPS,
    MIN_SWATCHES,
    PALETTE_FILE,
    chosen_screen,
    drag_step,
    hex_depth,
    palette_capture_size,
)
from drawbot.console import ask, say
from drawbot.platform import capture_position, pg, virtual_screen_bounds
from drawbot.swatches import (
    colors_close,
    detect_swatches,
    image_is_blank,
    images_similar,
    save_palette_preview,
)


def park_mouse(box):
    """Move the cursor off the hex table so it is not part of the screenshot."""
    left, top, _right, _bottom = box
    pg.moveTo(left - 40, top + 20)
    time.sleep(0.12)


def grab_palette(box):
    left, top, right, bottom = box
    width = max(1, right - left)
    height = max(1, bottom - top)
    park_mouse(box)
    shot = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True).convert("RGB")
    return shot, shot.width / width, shot.height / height


def palette_center(box):
    left, top, right, bottom = box
    return (left + right) // 2, (top + bottom) // 2


def drag_palette(box, direction, distance):
    """
    Drag the hex list with the left button. The wheel is not used, because
    that zoom changes the picture scale.
    direction -1 drags upward to reveal lower colors. +1 drags downward.
    """
    left, top, right, bottom = box
    center_x = (left + right) // 2
    margin = 36
    _margin_x, margin_y, _width, _height = palette_capture_size()
    # The photo continues below the color list. Drag inside the list.
    picker_bottom = min(bottom, top + margin_y + hex_depth())
    if picker_bottom - top < margin * 2 + 40:
        return
    distance = min(distance, picker_bottom - top - margin * 2)
    if direction < 0:
        start_y = top + margin + distance
        end_y = top + margin
    else:
        start_y = picker_bottom - margin - distance
        end_y = picker_bottom - margin

    pg.moveTo(center_x, start_y)
    pg.mouseDown(button="left")
    try:
        pg.moveTo(center_x, end_y, duration=0.2)
    finally:
        pg.mouseUp(button="left")


def scroll_once(box, before, direction):
    """
    Drag the picker one step. direction is -1 down the list or +1 back up.
    Returns the new screenshot, or None when that drag hit the top or bottom.
    """
    drag_palette(box, direction, drag_step())
    time.sleep(0.35)
    after, _scale_x, _scale_y = grab_palette(box)
    if images_similar(before, after):
        return None
    return after


def scroll_palette_to_end(box, direction):
    """Scroll until the color picker stops moving."""
    shot, _scale_x, _scale_y = grab_palette(box)
    for _step in range(MAX_SCROLL_STEPS):
        nxt = scroll_once(box, shot, direction)
        if nxt is None:
            return
        shot = nxt


def screen_swatches(box, shot, scale_x, scale_y):
    left, top, _right, _bottom = box
    swatches = []
    for item in detect_swatches(shot):
        swatches.append({
            "color": item["color"],
            "x": round(left + item["x"] / scale_x),
            "y": round(top + item["y"] / scale_y),
            "local_x": item["x"],
            "local_y": item["y"],
        })
    return swatches


def remember_color(colors, color):
    for existing in colors:
        if colors_close(existing, color):
            return False
    colors.append(color)
    return True


def collect_palette_colors(box, first_shot):
    """
    Read the visible hexes, then scroll the picker down until no new page appears.
    Scroll back to the top when finished.
    """
    pages = []
    colors = []

    def absorb(shot):
        scale_x = shot.width / max(1, box[2] - box[0])
        scale_y = shot.height / max(1, box[3] - box[1])
        found = screen_swatches(box, shot, scale_x, scale_y)
        local = [{"x": item["local_x"], "y": item["local_y"]} for item in found]
        pages.append((shot, local))
        added = 0
        for item in found:
            if remember_color(colors, item["color"]):
                added += 1
        return added

    visible = absorb(first_shot)
    say("ok", f"{visible} colors are already on screen.")
    say("step", "Dragging the color list down for the rest.")

    # Click the picker so the drag reaches the game, not the console.
    center_x, center_y = palette_center(box)
    pg.click(center_x, center_y)
    time.sleep(0.2)

    shot = first_shot
    moved = False
    empty_drags = 0
    for _step in range(MAX_SCROLL_STEPS):
        nxt = scroll_once(box, shot, -1)
        if nxt is None:
            if not moved:
                say("warn", "The color list did not move. Click the color table once so the game is in front, then run this step again.")
            break
        moved = True
        shot = nxt
        added = absorb(shot)
        say("step", f"Moved. {added} new colors, {len(colors)} in total.")
        if added == 0:
            empty_drags += 1
            if empty_drags >= 2:
                break
        else:
            empty_drags = 0

    say("step", "Dragging the color list back to the top.")
    scroll_palette_to_end(box, +1)
    return colors, pages


def color_index(color, ordered):
    """Index of color in the top-to-bottom picker list."""
    for index, existing in enumerate(ordered):
        if colors_close(existing, color):
            return index
    best_index = 0
    best_distance = None
    for index, existing in enumerate(ordered):
        distance = sum((channel - other) ** 2 for channel, other in zip(existing, color))
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best_index = index
    return best_index


def _sq_distance(first, second):
    return sum((channel - other) ** 2 for channel, other in zip(first, second))


def palette_owns(measured, target, ordered):
    """True when target is strictly the nearest saved color. A tie matches neither."""
    target_distance = _sq_distance(measured, target)
    for other in ordered:
        if other == target:
            continue
        if _sq_distance(measured, other) <= target_distance:
            return False
    return True


def find_swatch(box, color, ordered=None):
    """Return the current screen point of a palette color, if it is visible."""
    shot, scale_x, scale_y = grab_palette(box)
    best = None
    best_distance = None
    for swatch in screen_swatches(box, shot, scale_x, scale_y):
        measured = swatch["color"]
        if ordered:
            if not palette_owns(measured, color, ordered):
                continue
        elif not colors_close(measured, color):
            continue
        distance = _sq_distance(measured, color)
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = swatch
    if best is None:
        return None
    return best["x"], best["y"]


def search_direction(box, color, shot, direction, ordered=None):
    """
    Drag one way until the color is visible or the picker stops moving.
    A drag that does not change the hexes means the top or bottom was reached.
    """
    for _step in range(MAX_SCROLL_STEPS):
        nxt = scroll_once(box, shot, direction)
        if nxt is None:
            end = "bottom" if direction < 0 else "top"
            say("hint", f"The color list is at the {end}.")
            return None, shot
        shot = nxt
        found = find_swatch(box, color, ordered)
        if found:
            return found, shot
    return None, shot


def scroll_direction(target, ordered, visible_colors):
    """
    +1 scrolls toward the top of the list, -1 toward the bottom.
    The saved palette order is top to bottom, so a smaller index is above.
    """
    target_index = color_index(target, ordered)
    visible_indexes = [color_index(swatch, ordered) for swatch in visible_colors]
    if not visible_indexes:
        return -1, target_index
    low = min(visible_indexes)
    high = max(visible_indexes)
    if target_index < low:
        return +1, target_index
    if target_index > high:
        return -1, target_index
    # On this page but clipped. Nudge toward the nearer end of the visible range.
    if target_index <= (low + high) / 2:
        return +1, target_index
    return -1, target_index


def reveal_swatch(box, color, ordered=None):
    """
    Scroll the picker until color is fully on screen, then return its click point.
    Uses the saved top-to-bottom order to drag only toward that color.
    """
    found = find_swatch(box, color, ordered)
    if found:
        return found

    shot, scale_x, scale_y = grab_palette(box)
    if not ordered:
        found, shot = search_direction(box, color, shot, -1)
        if found:
            return found
        say("step", "Dragging the color list up.")
        found, _shot = search_direction(box, color, shot, +1)
        return found

    visible = [swatch["color"] for swatch in screen_swatches(box, shot, scale_x, scale_y)]
    direction, target_index = scroll_direction(color, ordered, visible)
    way = "up" if direction > 0 else "down"
    say("step", f"Dragging the color list {way}. This color is number {target_index + 1} on the list.")
    found, shot = search_direction(box, color, shot, direction, ordered)
    if found:
        return found

    other = -direction
    way = "up" if other > 0 else "down"
    say("step", f"Dragging the color list {way}.")
    found, _shot = search_direction(box, color, shot, other, ordered)
    return found


def palette_capture_box(anchor):
    """
    Small rectangle to the right and below the hovered hex-table corner.
    The palette does not fill the screen, and it may sit on a side monitor.
    """
    margin_x, margin_y, width, height = palette_capture_size()
    left = int(anchor.x) - margin_x
    top = int(anchor.y) - margin_y
    right = left + width
    bottom = top + height

    screen_left, screen_top, screen_right, screen_bottom = virtual_screen_bounds()
    if screen_right > screen_left and screen_bottom > screen_top:
        left = max(screen_left, left)
        top = max(screen_top, top)
        right = min(screen_right, right)
        bottom = min(screen_bottom, bottom)
    return left, top, right, bottom


def save_palette_colors(colors, path=PALETTE_FILE):
    """Write picker colors as CSV, top to bottom. A lower index is higher on the list."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["line", "index", "hex", "r", "g", "b"])
        for index, (red, green, blue) in enumerate(colors):
            game_line = index // 5 + 1
            writer.writerow([
                game_line,
                index,
                f"#{red:02X}{green:02X}{blue:02X}",
                red,
                green,
                blue,
            ])
    say("ok", f"Saved {len(colors)} colors to {path}.")


def load_palette_colors(path=PALETTE_FILE):
    """Return saved picker colors in top-to-bottom order, or None when the file is missing."""
    try:
        handle = open(path, encoding="utf-8", newline="")
    except FileNotFoundError:
        return None

    colors = []
    with handle:
        for row in csv.DictReader(handle):
            if row.get("r") and row.get("g") and row.get("b"):
                colors.append((int(row["r"]), int(row["g"]), int(row["b"])))
                continue
            token = (row.get("hex") or "").lstrip("#")
            if len(token) == 6:
                colors.append((int(token[0:2], 16), int(token[2:4], 16), int(token[4:6], 16)))
    return colors or None


def capture_palette_view():
    """
    Ask for the hex-table corner and photograph that area once.
    Returns (screenshot, box), or None to pick colors by hand.
    """
    say("hint", "Leave the drawing screen open, with the color list visible.", gap=True)
    while True:
        anchor = capture_position(
            "Hover the top-left corner of the color table, just outside the first color."
        )
        left, top, right, bottom = palette_capture_box(anchor)
        width = right - left
        height = bottom - top
        if width < 30 or height < 30:
            say("problem", "That corner is off the screen.")
            retry = ask("Try again? Press Enter to try again, N for no, or type manual.").lower()
            if retry in ("n", "no", "manual", "m"):
                return None
            continue

        pg.moveTo(int(anchor.x) - 180, int(anchor.y))
        time.sleep(0.3)
        shot = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True).convert("RGB")
        if image_is_blank(shot):
            say("problem", "That area came back black, so no colors could be read.")
            retry = ask("Leave the game window in front and point at the color table again. Press Enter to try again, N for no, or type manual.").lower()
            if retry in ("n", "no", "manual", "m"):
                return None
            continue

        found = detect_swatches(shot)
        if len(found) < MIN_SWATCHES:
            say("problem", f"Need at least {MIN_SWATCHES} colors in view.")
            width, height = chosen_screen()
            retry = ask(
                f"Point at the outer top-left corner of the color table. The game window should be {width} by {height}. "
                "Press Enter to try again, N for no, or type manual."
            ).lower()
            if retry in ("n", "no", "manual", "m"):
                return None
            continue

        return shot, (left, top, right, bottom)


def locate_palette_box():
    """Find the on-screen hex table without reading its colors again."""
    say("step", "Automatic mode.", gap=True)
    say("warn", "You are in automatic mode. Choose where the color table is, so the program can click each color.")
    say("hint", f"Colors are already saved in {PALETTE_FILE}.")
    captured = capture_palette_view()
    if captured is None:
        return None
    _shot, box = captured
    return box


def calibrate_palette():
    """
    Screenshot the hex table from the corner you hover, then scroll for the rest.
    Returns (colors, capture box), or None to pick by hand.
    """
    say("step", "Read the colors from the game.", gap=True)
    say("hint", "They are not saved yet, so this run will read them once.")
    width, height = chosen_screen()
    say("hint", f"The game window should be {width} by {height}, so the color table is full size.")
    say("hint", "The monitor itself can be a different size.")
    say("hint", "If you skip this, you will pick each color by hand.")
    choice = ask("Read the colors from the game? Press Enter for yes, or N for no.").lower()
    if choice in ("n", "no"):
        return None

    while True:
        captured = capture_palette_view()
        if captured is None:
            return None
        shot, box = captured
        colors, pages = collect_palette_colors(box, shot)
        save_palette_preview(pages)
        save_palette_colors(colors)
        say("ok", f"Found {len(colors)} colors.")

        answer = ask("Use these colors? Press Enter for yes, N to try again, or type manual.").lower()
        if answer in ("n", "no"):
            continue
        if answer in ("manual", "m"):
            return None

        return colors, box
