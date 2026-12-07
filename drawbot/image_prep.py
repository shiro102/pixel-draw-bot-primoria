"""Turn the source picture into a grid of palette colors, grouped for painting."""
from collections import Counter, defaultdict, deque
from functools import lru_cache
from math import atan2, cos, hypot
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageOps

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


# Oklab: a perceptual color space with separate lightness and chroma axes.
# No NumPy or additional dependencies are needed.
@lru_cache(maxsize=8192)
def _oklab(rgb):
    def linear(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def _distance(a, b):
    # A small lightness preference protects shading and line art.
    return (1.15 * (a[0] - b[0])) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def nearest_palette_color(color, palette):
    """Return the closest actual palette swatch in perceptual Oklab space."""
    source = _oklab(tuple(color))
    return min(palette, key=lambda rgb: _distance(source, _oklab(tuple(rgb))))


def _soft_tones(image, strength=1.0):
    """Lift midtones, keep dark outlines and white highlights, reduce saturation.

    strength=0 keeps original colors. strength=1 uses the soft reference look.
    No skin detector, orange tint, or global contrast boost is applied.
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
            src = _oklab(ref[x, y])
            smooth = sum(_distance(src, _oklab(ref[i, j])) < 0.045 ** 2
                         for i, j in coords)
            if smooth < 5:
                continue
            old_error = _distance(src, _oklab(current)) ** 0.5
            new_error = _distance(src, _oklab(candidate)) ** 0.5
            if new_error <= old_error + 0.025:
                sink[x, y] = candidate
    return out


def _ramp(value, anchors):
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        if value <= x1:
            return y0 + (value - x0) * (y1 - y0) / (x1 - x0)
    return anchors[-1][1]


def _clamp01(value):
    return max(0.0, min(1.0, value))


def map_image_to_palette(image, palette, *, tone_strength=1.0):
    """Match exact swatches, with a pastel-safe grade for sparse warm palettes.

    The game palette has a large gap between dark saturated colors and pale
    tints. Lift warm midtones across that gap rather than mapping skin to gray.
    Hue and chroma penalties avoid yellow skin and protect neutral clothing.
    No dithering or external dependencies. Set tone_strength=0 for plain Oklab.
    """
    if not 0 <= tone_strength <= 1:
        raise ValueError("tone_strength must be between 0 and 1")
    swatches = list(dict.fromkeys(tuple(int(c) for c in rgb) for rgb in palette))
    if not swatches:
        raise ValueError("palette must contain at least one RGB color")
    prepared = []
    for rgb in swatches:
        l, a, b = _oklab(rgb)
        chroma = hypot(a, b)
        prepared.append((rgb, l, a, b, chroma, atan2(b, a)))
    swatch_set = set(swatches)
    # Only apply the special warm grade if there is a genuine palette gap.
    # A rich/custom palette should not need to sacrifice midtone lightness.
    has_muted_warm_midtones = any(
        .48 < l < .78 and .025 < c < .085 and .12 < h < 1.95
        for _, l, _, _, c, h in prepared
    )
    sparse = not has_muted_warm_midtones
    source = image.convert("RGB")
    out = Image.new("RGB", source.size)

    @lru_cache(maxsize=65536)
    def closest(rgb):
        if rgb in swatch_set:
            return rgb
        l, a, b = _oklab(rgb)
        c, h = hypot(a, b), atan2(b, a)
        if not sparse or tone_strength == 0:
            return min(prepared, key=lambda p: _distance((l, a, b), p[1:4]))[0]
        base = _ramp(l, ((0, 0), (.22, .22), (.35, .39), (.48, .64),
                         (.65, .82), (.8, .91), (1, 1)))
        w = (_clamp01((c - .032) / .021) * _clamp01((l - .29) / .12)
             if .12 < h < 1.95 else 0.0)
        hair = _clamp01((h - 1.13) / .25)
        peach = _ramp(l, ((0, 0), (.29, .29), (.36, .43), (.43, .76),
                          (.52, .89), (.65, .94), (.8, .98), (1, 1)))
        gold = _ramp(l, ((0, 0), (.29, .29), (.4, .45), (.5, .62),
                         (.6, .83), (.72, .91), (.85, .96), (1, 1)))
        adjusted_l = base * (1 - w) + w * (peach * (1 - hair) + gold * hair)
        tl = l + tone_strength * (adjusted_l - l)
        ta, tb = a * (1 - .15 * tone_strength), b * (1 - .15 * tone_strength)
        w *= tone_strength

        def cost(p):
            _, pl, pa, pb, pc, ph = p
            distance = (tl - pl) ** 2 + (ta - pa) ** 2 + (tb - pb) ** 2
            hue_penalty = .075 if pc < .015 else .11 * (1 - cos(h - ph))
            excess_chroma = max(0.0, pc - c - .025)
            return distance + w * (hue_penalty + 1.8 * excess_chroma ** 2)

        return min(prepared, key=cost)[0]

    out.putdata([closest(rgb) for rgb in source.get_flattened_data()])
    return _despeckle(out, source)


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
    tone_strength=0 preserves source tones; 1 gives the soft, bright look.
    Set remove_edge_white=False for full-frame pictures with white highlights.
    """
    source = Image.open(image_path).convert("RGBA")

    # Optional background removal; full-frame images may have genuine white edges.
    if remove_edge_white:
        source = knock_out_edge_white(source)
    source = crop_content(source)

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

    # Grade after resize, before quantization. Avoid blurring fine line art.
    # Quantize colors. Prefer the real in-game swatches when we have them.
    if palette:
        quantized_rgb = map_image_to_palette(composed, palette, tone_strength=tone_strength)
    else:
        composed = _soft_tones(composed, tone_strength)
        quantized_rgb = composed.quantize(
            colors=colors,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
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
