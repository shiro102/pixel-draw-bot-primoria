"""Find hex color swatches in a palette screenshot. No mouse control."""
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw

from drawbot.config import PALETTE_CAPTURE_DEBUG_PATH, PALETTE_PREVIEW_PATH, SCROLL_MATCH
from drawbot.console import say
from drawbot.i18n import t


def detect_swatches(image):
    """
    Find hex color swatches inside a palette screenshot.

    A swatch is a compact, roughly square blob of nearly uniform color.
    Returns centers and average colors in image coordinates.
    """
    image = image.convert("RGB")
    width, height = image.size
    if width < 10 or height < 10:
        return []

    source = image.load()
    radius = 2
    max_range = 14
    core = bytearray(width * height)

    for y in range(radius, height - radius):
        row = y * width
        for x in range(radius, width - radius):
            rmin = gmin = bmin = 255
            rmax = gmax = bmax = 0
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    red, green, blue = source[x + dx, y + dy]
                    rmin = min(rmin, red)
                    rmax = max(rmax, red)
                    gmin = min(gmin, green)
                    gmax = max(gmax, green)
                    bmin = min(bmin, blue)
                    bmax = max(bmax, blue)
            if (rmax - rmin) <= max_range and (gmax - gmin) <= max_range and (bmax - bmin) <= max_range:
                core[row + x] = 1

    visited = bytearray(width * height)
    components = []
    for y in range(height):
        for x in range(width):
            start = y * width + x
            if visited[start] or not core[start]:
                continue

            queue = deque([(x, y)])
            visited[start] = 1
            count = 0
            sum_x = 0
            sum_y = 0
            min_x = max_x = x
            min_y = max_y = y
            # Stay with this hex. A dark swatch is only a few steps from the
            # dark panel, so growing into any flat neighbor swallows the hex.
            seed = source[x, y]

            while queue:
                cx, cy = queue.popleft()
                count += 1
                sum_x += cx
                sum_y += cy
                min_x = min(min_x, cx)
                max_x = max(max_x, cx)
                min_y = min(min_y, cy)
                max_y = max(max_y, cy)
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if nx < 0 or ny < 0 or nx >= width or ny >= height:
                        continue
                    index = ny * width + nx
                    if visited[index] or not core[index]:
                        continue
                    red, green, blue = source[nx, ny]
                    if max(abs(red - seed[0]), abs(green - seed[1]), abs(blue - seed[2])) > max_range:
                        continue
                    visited[index] = 1
                    queue.append((nx, ny))

            box_w = max_x - min_x + 1
            box_h = max_y - min_y + 1
            # A hex swatch is at least 0.4 % of the image area.  Noise patches
            # and tiny uniform specks are much smaller and must not skew the
            # median used later to identify the typical swatch size.
            min_pixels = max(30, int(width * height * 0.004))
            if count < min_pixels or box_w == 0 or box_h == 0:
                continue

            aspect = box_w / box_h
            fill = count / (box_w * box_h)
            # Hex swatches are compact and nearly square. Strips, buttons, and a
            # blank black capture are not.
            if aspect < 0.6 or aspect > 1.7 or fill < 0.5:
                continue
            if count > width * height * 0.2:
                continue
            edge = radius + 1
            if min_x <= edge or min_y <= edge or max_x >= width - edge - 1 or max_y >= height - edge - 1:
                continue

            components.append({
                "count": count,
                "box_h": box_h,
                "x": sum_x / count,
                "y": sum_y / count,
            })

    if not components:
        return []

    areas = sorted(component["count"] for component in components)
    typical_area = areas[len(areas) // 2]
    typical_height = sorted(component["box_h"] for component in components)[len(components) // 2]
    kept = []
    for component in components:
        if not (typical_area * 0.55 <= component["count"] <= typical_area * 1.8):
            continue
        if component["box_h"] < typical_height * 0.72:
            continue

        cx = int(round(component["x"]))
        cy = int(round(component["y"]))
        samples = []
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                sx = cx + dx
                sy = cy + dy
                if 0 <= sx < width and 0 <= sy < height:
                    samples.append(source[sx, sy])
        color = tuple(sum(sample[channel] for sample in samples) // len(samples) for channel in range(3))
        kept.append({
            "color": color,
            "x": component["x"],
            "y": component["y"],
        })

    return kept


def save_palette_capture_debug(image, swatches, output_path=PALETTE_CAPTURE_DEBUG_PATH):
    """Save one failed capture with a magenta dot on each swatch that was found."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    frame = image.convert("RGB").copy()
    draw = ImageDraw.Draw(frame)
    for swatch in swatches:
        x = swatch["x"]
        y = swatch["y"]
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(255, 0, 255), width=2)
    frame.save(output_path)
    say("hint", t("saved_palette_debug", path=output_path, count=len(swatches)))


def save_palette_preview(pages, output_path=PALETTE_PREVIEW_PATH):
    """
    Stack each scrolled view, with a magenta dot on every swatch.
    pages is a list of (image, swatches in that image).
    """
    if not pages:
        return

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    gap = 16
    width = max(image.width for image, _swatches in pages)
    height = sum(image.height for image, _swatches in pages) + gap * (len(pages) - 1)
    sheet = Image.new("RGB", (width, height), (24, 24, 24))
    cursor_y = 0
    for image, swatches in pages:
        frame = image.convert("RGB").copy()
        draw = ImageDraw.Draw(frame)
        for swatch in swatches:
            x = swatch["x"]
            y = swatch["y"]
            draw.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(255, 0, 255), width=2)
        sheet.paste(frame, (0, cursor_y))
        cursor_y += frame.height + gap
    sheet.save(output_path)
    say("ok", t("saved_check", path=output_path))


def colors_close(first, second, tolerance=SCROLL_MATCH):
    return all(abs(channel - other) <= tolerance for channel, other in zip(first, second))


def images_similar(first, second):
    """True when two palette shots are the same scroll position."""
    if first.size != second.size:
        return False
    left = list(first.resize((32, 40)).get_flattened_data())
    right = list(second.resize((32, 40)).get_flattened_data())
    difference = 0
    for a, b in zip(left, right):
        difference += abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
    return difference / (len(left) * 3) < 2.5


def image_is_blank(image):
    """True when a capture came back black and has no palette in it."""
    sample = image.resize((24, 24))
    pixels = list(sample.getdata())
    average = sum(sum(pixel[:3]) for pixel in pixels) / (len(pixels) * 3)
    return average < 8
