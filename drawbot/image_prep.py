"""Turn the source picture into a grid of palette colors, grouped for painting."""
from collections import defaultdict, deque
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps

from drawbot.config import BACKGROUND_RGB, PREVIEW_PATH
from drawbot.console import say
from drawbot.i18n import t


def crop_content(img_rgba, white_threshold=245, diff_threshold=30):
    """
    Crop unnecessary margins.
    Priority:
    1) If image has useful transparency, crop by alpha.
    2) Otherwise, crop by difference from white background.
    """
    alpha = img_rgba.getchannel("A")
    alpha_bbox = alpha.point(lambda p: 255 if p > 10 else 0).getbbox()

    if alpha_bbox:
        return img_rgba.crop(alpha_bbox)

    # No useful transparency -> detect non-white content
    rgb = img_rgba.convert("RGB")
    white_bg = Image.new("RGB", rgb.size, (255, 255, 255))
    diff = ImageChops.difference(rgb, white_bg)

    # Stronger threshold = more aggressive crop
    mask = diff.convert("L").point(lambda p: 255 if p > diff_threshold else 0)
    bbox = mask.getbbox()

    if bbox:
        return img_rgba.crop(bbox)

    return img_rgba


def nearest_palette_color(color, palette):
    """Return the palette RGB closest to color."""
    cr, cg, cb = color
    best = palette[0]
    best_distance = None
    for candidate in palette:
        pr, pg, pb = candidate
        distance = (cr - pr) ** 2 + (cg - pg) ** 2 + (cb - pb) ** 2
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = candidate
    return best


def map_image_to_palette(image, palette):
    """Replace every pixel with the nearest color from the game palette."""
    source = image.load()
    mapped = Image.new("RGB", image.size)
    output = mapped.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            output[x, y] = nearest_palette_color(source[x, y], palette)
    return mapped


def knock_out_edge_white(img_rgba, threshold=245):
    """
    Make near-white pixels that touch the image border transparent.
    White enclosed by the drawing, such as a character's face, stays opaque.
    """
    image = img_rgba.convert("RGBA")
    width, height = image.size
    pixels = image.load()

    def is_outside(x, y):
        red, green, blue, alpha = pixels[x, y]
        if alpha < 10:
            return True
        return red >= threshold and green >= threshold and blue >= threshold

    seen = bytearray(width * height)
    queue = deque()
    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if x < 0 or y < 0 or x >= width or y >= height:
            continue
        index = y * width + x
        if seen[index]:
            continue
        seen[index] = 1
        if not is_outside(x, y):
            continue
        red, green, blue, _alpha = pixels[x, y]
        pixels[x, y] = (red, green, blue, 0)
        queue.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))

    return image


def prepare_image(image_path, grid, colors, palette=None):
    """
    Returns:
    - quantized_rgb: final quantized RGB image (grid x grid)
    - alpha_mask: final alpha mask (grid x grid)

    When palette is provided, pixels are matched to those exact game colors.
    """
    source = Image.open(image_path).convert("RGBA")

    # Drop the outside white backdrop. White inside the outline is kept.
    source = knock_out_edge_white(source)
    source = crop_content(source)

    # Enhance visibility before resizing
    rgb = source.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.25)
    rgb = ImageEnhance.Color(rgb).enhance(1.15)
    rgb = rgb.filter(ImageFilter.SHARPEN)

    # Put enhanced RGB back with original alpha
    source = Image.merge("RGBA", (*rgb.split(), source.getchannel("A")))

    # Resize to fit inside the grid while preserving aspect ratio
    resized = ImageOps.contain(source, (grid, grid), Image.Resampling.LANCZOS)

    # Center on transparent canvas
    canvas_rgba = Image.new("RGBA", (grid, grid), (255, 255, 255, 0))
    paste_x = (grid - resized.width) // 2
    paste_y = (grid - resized.height) // 2
    canvas_rgba.paste(resized, (paste_x, paste_y), resized)

    # Composite onto white for quantization
    white_bg = Image.new("RGBA", (grid, grid), BACKGROUND_RGB + (255,))
    composed = Image.alpha_composite(white_bg, canvas_rgba).convert("RGB")

    # Quantize colors. Prefer the real in-game swatches when we have them.
    if palette:
        quantized_rgb = map_image_to_palette(composed, palette)
    else:
        quantized_rgb = composed.quantize(
            colors=colors,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE
        ).convert("RGB")

    alpha_mask = canvas_rgba.getchannel("A")
    return quantized_rgb, alpha_mask


def save_preview(quantized_rgb, alpha_mask, output_path=PREVIEW_PATH, scale=20):
    """
    Save a large preview image so you can inspect the pixel art.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    preview_rgba = quantized_rgb.convert("RGBA")
    preview_rgba.putalpha(alpha_mask)

    # Light gray backdrop so drawn white stays visible in the preview.
    white_bg = Image.new("RGBA", preview_rgba.size, (220, 220, 220, 255))
    merged = Image.alpha_composite(white_bg, preview_rgba)

    merged = merged.resize(
        (merged.width * scale, merged.height * scale),
        Image.Resampling.NEAREST
    )
    merged.save(output_path)
    say("ok", t("saved_preview", path=output_path))


def is_background_color(color):
    """True when a color is close enough to the empty-canvas white to skip."""
    return all(
        abs(channel - target) <= 12
        for channel, target in zip(color, BACKGROUND_RGB)
    )


def group_pixels_by_color(quantized_rgb, alpha_mask, skip_background=True):
    """
    Group pixels by color to reduce color switching during painting.
    """
    groups = defaultdict(list)

    for y in range(quantized_rgb.height):
        for x in range(quantized_rgb.width):
            alpha = alpha_mask.getpixel((x, y))
            if alpha < 20:
                continue

            color = quantized_rgb.getpixel((x, y))

            # Opaque white belongs to the drawing. Only the transparent
            # backdrop, already skipped above, is empty space.
            if skip_background and alpha < 250 and is_background_color(color):
                continue

            groups[color].append((x, y))

    return groups
