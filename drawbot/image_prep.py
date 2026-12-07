"""Turn the source picture into a grid of palette colors, grouped for painting."""
from collections import Counter, defaultdict, deque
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
    """Return the palette RGB closest to color (Euclidean RGB distance)."""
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


def _despeckle(image, reference=None):
    """Conservative cleanup: only replace an isolated pixel in a smooth area.

    A strict 5-of-8 majority and a color-error guard preserve fine features.
    All decisions use the unchanged input, so the pass cannot propagate.
    """
    pixels = image.load()
    reference_rgb = (reference if reference is not None else image).convert("RGB")
    ref = reference_rgb.load()
    out = image.copy()
    sink = out.load()
    for y in range(1, image.height - 1):
        for x in range(1, image.width - 1):
            current = pixels[x, y]
            coords = [(x + dx, y + dy) for dy in (-1, 0, 1)
                      for dx in (-1, 0, 1) if dx or dy]
            neighbors = [pixels[i, j] for i, j in coords]
            if current in (pixels[x-1, y], pixels[x+1, y],
                           pixels[x, y-1], pixels[x, y+1]):
                continue
            candidate, count = Counter(neighbors).most_common(1)[0]
            if count < 5 or candidate == current:
                continue
            # Only replace if the source pixel is smooth in the reference image.
            rr, rg, rb = ref[x, y]
            smooth = sum(
                abs(rr - ref[i, j][0]) + abs(rg - ref[i, j][1]) + abs(rb - ref[i, j][2]) < 35
                for i, j in coords
            )
            if smooth < 5:
                continue
            sink[x, y] = candidate
    return out


def _soft_tones(image, strength=1.0):
    """Lift midtones, keep dark outlines and white highlights, reduce saturation.

    strength=0 keeps original colors. strength=1 uses the soft reference look.
    """
    if not 0 <= strength <= 1:
        raise ValueError("tone_strength must be between 0 and 1")
    image = image.convert("RGB")
    if strength == 0:
        return image
    # A gentle toe preserves blacks; highlights roll off toward white.
    anchors = ((0, 0), (24, 24), (48, 65), (80, 132),
               (120, 185), (180, 232), (255, 255))
    lut = []
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        for x in range(x0, x1):
            y = y0 + (x - x0) * (y1 - y0) / (x1 - x0)
            lut.append(round(x + strength * (y - x)))
    lut.append(255)
    lifted = image.point(lut * 3)
    return ImageEnhance.Color(lifted).enhance(1.0 - 0.22 * strength)


def map_image_to_palette(image, palette):
    """Replace every pixel with the nearest palette color (RGB Euclidean), then despeckle."""
    source = image.load()
    mapped = Image.new("RGB", image.size)
    output = mapped.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            output[x, y] = nearest_palette_color(source[x, y], palette)
    return _despeckle(mapped, image)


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


def prepare_image(image_path, grid, colors, palette=None, *,
                  tone_strength=1.0, remove_edge_white=True):
    """
    Returns:
    - quantized_rgb: final quantized RGB image (grid x grid)
    - alpha_mask: final alpha mask (grid x grid)

    When palette is provided, pixels are matched to those exact game colors.
    tone_strength=0 preserves source tones; 1 gives the soft, bright look (no-palette path only).
    Set remove_edge_white=False for full-frame pictures with white highlights.
    """
    source = Image.open(image_path).convert("RGBA")

    # Optional background removal; full-frame images may have genuine white edges.
    if remove_edge_white:
        source = knock_out_edge_white(source)
    source = crop_content(source)

    # Boost contrast, saturation and sharpness before downscaling so the
    # resize blends pre-enhanced colors rather than washing them out.
    rgb = source.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.25)
    rgb = ImageEnhance.Color(rgb).enhance(1.15)
    rgb = rgb.filter(ImageFilter.SHARPEN)
    source = Image.merge("RGBA", (*rgb.split(), source.getchannel("A")))

    # Resize to fit inside the grid while preserving aspect ratio
    resized = ImageOps.contain(source, (grid, grid), Image.Resampling.LANCZOS)

    # Center on transparent canvas
    canvas_rgba = Image.new("RGBA", (grid, grid), (255, 255, 255, 0))
    paste_x = (grid - resized.width) // 2
    paste_y = (grid - resized.height) // 2
    # Copy RGBA directly. Using the alpha channel as a paste mask here would
    # multiply semi-transparent alpha by itself.
    canvas_rgba.paste(resized, (paste_x, paste_y))

    # Composite onto white for quantization
    white_bg = Image.new("RGBA", (grid, grid), BACKGROUND_RGB + (255,))
    composed = Image.alpha_composite(white_bg, canvas_rgba).convert("RGB")

    # Quantize colors. Prefer the real in-game swatches when we have them.
    if palette:
        quantized_rgb = map_image_to_palette(composed, palette)
    else:
        composed = _soft_tones(composed, tone_strength)
        quantized_rgb = composed.quantize(
            colors=colors,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        ).convert("RGB")

    alpha_mask = canvas_rgba.getchannel("A")
    return quantized_rgb, alpha_mask


def save_preview(quantized_rgb, alpha_mask, output_path=PREVIEW_PATH, scale=20, *, skip_background=True):
    """
    Save a large preview image so you can inspect the pixel art.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    preview_rgba = quantized_rgb.convert("RGBA")
    # The painter uses opaque swatches. Preview exactly the cells it will paint,
    # not a semi-transparent approximation of them.
    paint_mask = Image.new("L", alpha_mask.size, 0)
    for pixels in group_pixels_by_color(quantized_rgb, alpha_mask, skip_background=skip_background).values():
        for x, y in pixels:
            paint_mask.putpixel((x, y), 255)
    preview_rgba.putalpha(paint_mask)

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
