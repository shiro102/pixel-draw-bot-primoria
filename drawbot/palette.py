"""Photograph the in-game hex table, scroll it, and click the right swatch."""
import csv
import time

from PIL import ImageGrab

from drawbot.config import (
    MAX_SCROLL_STEPS,
    MIN_SWATCHES,
    PALETTE_FILE,
    SWATCH_MAX_CHANNEL_ERROR,
    chosen_screen,
    drag_step,
    hex_depth,
    palette_capture_size,
)
from drawbot.console import ask, say
from drawbot.i18n import means_manual, means_no, means_stop, t
from drawbot.platform import capture_position, pg, virtual_screen_bounds
from drawbot.swatches import (
    colors_close,
    detect_swatches,
    image_is_blank,
    images_similar,
    save_palette_capture_debug,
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
    say("ok", t("colors_on_screen", count=visible))
    say("step", t("drag_down_rest"))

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
                say("warn", t("list_did_not_move"))
            break
        moved = True
        shot = nxt
        added = absorb(shot)
        say("step", t("moved_colors", added=added, count=len(colors)))
        if added == 0:
            empty_drags += 1
            if empty_drags >= 2:
                break
        else:
            empty_drags = 0

    say("step", t("drag_back_top"))
    scroll_palette_to_end(box, +1)
    return colors, pages


def color_index(color, ordered):
    """Index of color in the top-to-bottom picker list."""
    for index, existing in enumerate(ordered):
        if tuple(existing) == tuple(color):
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


def closest_swatch(swatches, color, ordered=None):
    """Return the visible swatch nearest to color.

    A neighboring palette color, photographed exactly, is left for its own search.
    A slightly shaded reading of the requested color still wins, which is what the
    close gray steps (#333333, #444444) need.
    """
    best = None
    best_distance = None
    for swatch in swatches:
        distance = _sq_distance(swatch["color"], color)
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = swatch
    if best is None:
        return None
    if not ordered:
        if max(abs(a - b) for a, b in zip(best["color"], color)) > SWATCH_MAX_CHANNEL_ERROR:
            return None
        return best
    limit = None
    for other in ordered:
        if tuple(other) == tuple(color):
            continue
        distance = _sq_distance(other, color)
        if limit is None or distance < limit:
            limit = distance
    if limit is not None and best_distance >= limit:
        return None
    return best


def find_swatch(box, color, ordered=None):
    """Return the current screen point of a palette color, if it is visible."""
    shot, scale_x, scale_y = grab_palette(box)
    chosen = closest_swatch(screen_swatches(box, shot, scale_x, scale_y), color, ordered)
    if chosen is None:
        return None
    return chosen["x"], chosen["y"]


def search_direction(box, color, shot, direction, ordered=None):
    """
    Drag one way until the color is visible or the picker stops moving.
    A drag that does not change the hexes means the top or bottom was reached.
    """
    for _step in range(MAX_SCROLL_STEPS):
        nxt = scroll_once(box, shot, direction)
        if nxt is None:
            end = t("end_bottom") if direction < 0 else t("end_top")
            say("hint", t("list_at_end", end=end))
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
        say("step", t("drag_up"))
        found, _shot = search_direction(box, color, shot, +1)
        return found

    visible = [swatch["color"] for swatch in screen_swatches(box, shot, scale_x, scale_y)]
    direction, target_index = scroll_direction(color, ordered, visible)
    way = t("way_up") if direction > 0 else t("way_down")
    say("step", t("drag_way", way=way, number=target_index + 1))
    found, shot = search_direction(box, color, shot, direction, ordered)
    if found:
        return found

    other = -direction
    way = t("way_up") if other > 0 else t("way_down")
    say("step", t("drag_way_only", way=way))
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
    say("ok", t("saved_colors", count=len(colors), path=path))


def load_palette_colors(path=PALETTE_FILE):
    """Return saved picker colors in top-to-bottom order, or None when the file is missing."""
    try:
        handle = open(path, encoding="utf-8", newline="")
    except FileNotFoundError:
        return None

    colors = []
    with handle:
        for line_number, row in enumerate(csv.DictReader(handle), start=2):
            try:
                token = (row.get("hex") or "").strip().lstrip("#")
                if all(row.get(k) not in (None, "") for k in ("r", "g", "b")):
                    rgb = tuple(int(row[k]) for k in ("r", "g", "b"))
                    if token and (len(token) != 6 or int(token, 16) != int.from_bytes(bytes(rgb), "big")):
                        raise ValueError("hex/RGB mismatch")
                elif len(token) == 6:
                    rgb = tuple(int(token[i:i+2], 16) for i in (0, 2, 4))
                else:
                    raise ValueError("missing RGB")
                if any(c < 0 or c > 255 for c in rgb):
                    raise ValueError("RGB outside 0..255")
            except (ValueError, TypeError, OverflowError) as exc:
                raise ValueError(f"Invalid palette row {line_number}: {exc}") from exc
            if rgb not in colors:
                colors.append(rgb)
    return colors or None


def capture_palette_view():
    """
    Ask for the hex-table corner and photograph that area once.
    Returns (screenshot, box), or None to pick colors by hand.
    """
    say("hint", t("leave_screen"), gap=True)
    while True:
        anchor = capture_position(t("hover_table"))
        left, top, right, bottom = palette_capture_box(anchor)
        width = right - left
        height = bottom - top
        if width < 30 or height < 30:
            say("problem", t("corner_off"))
            retry = ask(t("try_again"))
            if means_stop(retry):
                return None
            continue

        pg.moveTo(int(anchor.x) - 180, int(anchor.y))
        time.sleep(0.3)
        shot = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True).convert("RGB")
        if image_is_blank(shot):
            save_palette_capture_debug(shot, [])
            say("problem", t("black_area"))
            retry = ask(t("point_again"))
            if means_stop(retry):
                return None
            continue

        found = detect_swatches(shot)
        if len(found) < MIN_SWATCHES:
            save_palette_capture_debug(shot, found)
            say("problem", t("need_colors", count=MIN_SWATCHES))
            width, height = chosen_screen()
            retry = ask(t("point_corner", width=width, height=height))
            if means_stop(retry):
                return None
            continue

        return shot, (left, top, right, bottom)


def locate_palette_box():
    """Find the on-screen hex table without reading its colors again."""
    say("step", t("automatic_mode"), gap=True)
    say("warn", t("automatic_warn"))
    say("hint", t("colors_saved_in", path=PALETTE_FILE))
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
    say("step", t("read_colors"), gap=True)
    say("hint", t("not_saved_yet"))
    width, height = chosen_screen()
    say("hint", t("window_full", width=width, height=height))
    say("hint", t("monitor_different"))
    say("hint", t("skip_pick_by_hand"))
    choice = ask(t("ask_read"))
    if means_no(choice):
        return None

    while True:
        captured = capture_palette_view()
        if captured is None:
            return None
        shot, box = captured
        colors, pages = collect_palette_colors(box, shot)
        save_palette_preview(pages)
        save_palette_colors(colors)
        say("ok", t("found_colors", count=len(colors)))

        answer = ask(t("ask_use"))
        if means_no(answer):
            continue
        if means_manual(answer):
            return None

        return colors, box
