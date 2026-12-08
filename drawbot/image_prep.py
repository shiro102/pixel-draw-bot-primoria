"""Turn the source picture into a grid of palette colors, grouped for painting."""
from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageOps, ImageFilter

from drawbot.config import BACKGROUND_RGB, PREVIEW_PATH
from drawbot.console import say
from drawbot.i18n import t


def crop_content(img_rgba, white_threshold=245, diff_threshold=30):
    alpha = img_rgba.getchannel("A")
    alpha_bbox = alpha.point(lambda p: 255 if p > 10 else 0).getbbox()
    if alpha_bbox:
        return img_rgba.crop(alpha_bbox)
    rgb = img_rgba.convert("RGB")
    white_bg = Image.new("RGB", rgb.size, (255, 255, 255))
    diff = ImageChops.difference(rgb, white_bg)
    mask = diff.convert("L").point(lambda p: 255 if p > diff_threshold else 0)
    bbox = mask.getbbox()
    return img_rgba.crop(bbox) if bbox else img_rgba


@lru_cache(maxsize=8192)
def _oklab(rgb):
    def linear(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def _perceptual_distance(c1, c2):
    l1, a1, b1 = _oklab(c1)
    l2, a2, b2 = _oklab(c2)
    return (1.15 * (l1 - l2)) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2


def nearest_palette_color(color, palette):
    best = palette[0]
    best_distance = None
    for candidate in palette:
        distance = _perceptual_distance(color, candidate)
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = candidate
    return best


def _palette_preserving_grade(image, tone_strength=1.0):
    """Gently restore skin and cool colors before fixed-palette matching."""
    if tone_strength <= 0:
        return image

    out = ImageEnhance.Brightness(image).enhance(1.03)
    out = ImageEnhance.Contrast(out).enhance(1.02)
    out = ImageEnhance.Color(out).enhance(1.10)

    pixels = out.load()
    width, height = out.size

    warm = 26 * tone_strength
    cool = 10 * tone_strength
    lip = 8 * tone_strength

    for y in range(height):
        for x in range(width):
            red, green, blue = pixels[x, y]
            high = max(red, green, blue)
            low = min(red, green, blue)
            sat = 0.0 if high == 0 else (high - low) / high
            lum = (red + green + blue) / 3.0

            likely_skin = (
                70 <= lum <= 235 and
                sat <= 0.32 and
                red >= green - 18 and
                blue >= green - 8 and
                red >= blue - 18
            )
            likely_blue = (
                blue > red + 10 and
                blue >= green and
                lum >= 35 and
                sat <= 0.75
            )
            likely_lip = (
                red >= green + 10 and
                red >= blue + 6 and
                lum >= 55
            )

            if likely_skin:
                red = min(255, int(round(red + warm)))
                green = min(255, int(round(green + warm * 0.32)))
                blue = max(0, int(round(blue - warm * 0.40)))
            elif likely_blue:
                green = min(255, int(round(green + cool * 0.30)))
                blue = min(255, int(round(blue + cool)))
            elif likely_lip:
                red = min(255, int(round(red + lip)))

            pixels[x, y] = (red, green, blue)

    return out


def _despeckle(image, reference=None):
    pixels = image.load()
    reference_rgb = (reference if reference is not None else image).load()
    width, height = image.size
    cleaned = image.copy()
    out = cleaned.load()

    for y in range(1, height - 1):
        for x in range(1, width - 1):
            center = pixels[x, y]
            neighbors = [
                pixels[x - 1, y - 1], pixels[x, y - 1], pixels[x + 1, y - 1],
                pixels[x - 1, y],                         pixels[x + 1, y],
                pixels[x - 1, y + 1], pixels[x, y + 1], pixels[x + 1, y + 1],
            ]
            counts = Counter(neighbors)
            replacement, count = counts.most_common(1)[0]
            if replacement == center or count < 5:
                continue
            reference_center = reference_rgb[x, y]
            center_error = sum((channel - target) ** 2 for channel, target in zip(center, reference_center))
            replacement_error = sum((channel - target) ** 2 for channel, target in zip(replacement, reference_center))
            if replacement_error + 64 < center_error:
                out[x, y] = replacement
    return cleaned


def map_image_to_palette(image, palette):
    source = image.load()
    mapped = Image.new("RGB", image.size)
    output = mapped.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            output[x, y] = nearest_palette_color(source[x, y], palette)
    return _despeckle(mapped, image)


def knock_out_edge_white(img_rgba, threshold=245):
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


def prepare_image(image_path, grid, colors, palette=None, *, tone_strength=1.0, remove_edge_white=True):
    source = Image.open(image_path).convert("RGBA")
    if remove_edge_white:
        source = knock_out_edge_white(source)
    source = crop_content(source)

    rgb = source.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.15)
    rgb = ImageEnhance.Color(rgb).enhance(1.05)
    rgb = rgb.filter(ImageFilter.SHARPEN)
    source = Image.merge("RGBA", (*rgb.split(), source.getchannel("A")))

    resized = ImageOps.contain(source, (grid, grid), Image.Resampling.LANCZOS)
    canvas_rgba = Image.new("RGBA", (grid, grid), (255, 255, 255, 0))
    canvas_rgba.paste(resized, ((grid - resized.width) // 2, (grid - resized.height) // 2))

    white_bg = Image.new("RGBA", (grid, grid), BACKGROUND_RGB + (255,))
    composed = Image.alpha_composite(white_bg, canvas_rgba).convert("RGB")

    if palette:
        composed = _palette_preserving_grade(composed, tone_strength)
        quantized_rgb = map_image_to_palette(composed, palette)
    else:
        quantized_rgb = composed.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")

    alpha_mask = canvas_rgba.getchannel("A")
    return quantized_rgb, alpha_mask


def save_preview(quantized_rgb, alpha_mask, output_path=PREVIEW_PATH, scale=20, *, skip_background=True):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    preview_rgba = quantized_rgb.convert("RGBA")
    paint_mask = Image.new("L", alpha_mask.size, 0)
    for pixels in group_pixels_by_color(quantized_rgb, alpha_mask, skip_background=skip_background).values():
        for x, y in pixels:
            paint_mask.putpixel((x, y), 255)
    preview_rgba.putalpha(paint_mask)
    white_bg = Image.new("RGBA", preview_rgba.size, (220, 220, 220, 255))
    merged = Image.alpha_composite(white_bg, preview_rgba)
    merged = merged.resize((merged.width * scale, merged.height * scale), Image.Resampling.NEAREST)
    merged.save(output_path)
    say("ok", t("saved_preview", path=output_path))


def is_background_color(color):
    return all(abs(channel - target) <= 12 for channel, target in zip(color, BACKGROUND_RGB))


def group_pixels_by_color(quantized_rgb, alpha_mask, skip_background=True):
    groups = defaultdict(list)
    for y in range(quantized_rgb.height):
        for x in range(quantized_rgb.width):
            alpha = alpha_mask.getpixel((x, y))
            if alpha < 20:
                continue
            color = quantized_rgb.getpixel((x, y))
            if skip_background and alpha < 250 and is_background_color(color):
                continue
            groups[color].append((x, y))
    return groups
