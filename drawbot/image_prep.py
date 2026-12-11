"""Turn the source picture into a grid of palette colors, grouped for painting."""
from collections import defaultdict, deque
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageOps

from drawbot.config import (
    BACKGROUND_RGB, PREVIEW_PATH, DEFAULT_IMAGE_MODE,
    OKLAB_LIGHTNESS_WEIGHT, DIFFUSION_STRENGTH,
    DIFFUSION_EDGE_LOW, DIFFUSION_EDGE_HIGH, DIFFUSION_ERROR_LIMIT,
    RGB_CONTRAST, RGB_SATURATION, RGB_SHARPEN_STRENGTH, RGB_SHARPEN_LIMIT,
)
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
    return (OKLAB_LIGHTNESS_WEIGHT * (l1 - l2)) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2


def nearest_palette_color(color, palette):
    best = palette[0]
    best_distance = None
    for candidate in palette:
        distance = _perceptual_distance(color, candidate)
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = candidate
    return best


# Matrix coefficients follow the standard OKLab transform.
_RGB_TO_LMS = np.array([
    [0.4122214708, 0.5363325363, 0.0514459929],
    [0.2119034982, 0.6806995451, 0.1073969566],
    [0.0883024619, 0.2817188376, 0.6299787005],
])
_LMS_TO_OKLAB = np.array([
    [0.2104542553, 0.7936177850, -0.0040720468],
    [1.9779984951, -2.4285922050, 0.4505937099],
    [0.0259040371, 0.7827717662, -0.8086757660],
])


def rgb_to_oklab(rgb):
    """Convert sRGB values in [0, 255] to OKLab, retaining array shape."""
    rgb = np.asarray(rgb, dtype=np.float64) / 255.0
    linear = np.where(rgb <= 0.04045, rgb / 12.92,
                      ((rgb + 0.055) / 1.055) ** 2.4)
    return np.cbrt(linear @ _RGB_TO_LMS.T) @ _LMS_TO_OKLAB.T


def _palette_arrays(palette):
    rgb = np.asarray(palette)
    if (rgb.ndim != 2 or rgb.shape[0] == 0 or rgb.shape[1] != 3
            or not np.issubdtype(rgb.dtype, np.integer)
            or np.any(rgb < 0) or np.any(rgb > 255)):
        raise ValueError("A non-empty palette of integer RGB swatches is required.")
    rgb = rgb.astype(np.uint8)
    return rgb, rgb_to_oklab(rgb)


def nearest_oklab_index(target, palette_lab):
    diff = palette_lab - target
    diff[:, 0] *= OKLAB_LIGHTNESS_WEIGHT
    return int(np.argmin(np.sum(diff * diff, axis=1)))


def quantize_oklab(image, palette):
    """Direct perceptual matching: no grading, smoothing or diffusion."""
    source_lab = rgb_to_oklab(np.asarray(image.convert("RGB")))
    palette_rgb, palette_lab = _palette_arrays(palette)
    flat = source_lab.reshape(-1, 3)
    indices = np.empty(len(flat), dtype=np.intp)
    # Chunk the vectorized calculation to bound memory at 128 x 128.
    for start in range(0, len(flat), 512):
        diff = flat[start:start + 512, None, :] - palette_lab[None, :, :]
        diff[..., 0] *= OKLAB_LIGHTNESS_WEIGHT
        indices[start:start + 512] = np.argmin(np.sum(diff * diff, axis=2), axis=1)
    return Image.fromarray(palette_rgb[indices].reshape(source_lab.shape))


def enhance_rgb(image, alpha_mask=None):
    """Gentle RGB grading and bounded, grid-scale luminance sharpening.

    Only fully opaque cells are enhanced. Transparent padding cannot affect
    the contrast pivot or sharpening of adjacent cells.
    """
    if not (0 <= RGB_CONTRAST <= 2 and 0 <= RGB_SATURATION <= 2
            and 0 <= RGB_SHARPEN_STRENGTH <= 2 and 0 <= RGB_SHARPEN_LIMIT <= 255):
        raise ValueError("Invalid Enhanced RGB settings.")
    rgb = np.asarray(image.convert("RGB"), dtype=np.float64)
    opaque = (np.ones(rgb.shape[:2], dtype=bool) if alpha_mask is None
              else np.asarray(alpha_mask) >= 250)
    if opaque.shape != rgb.shape[:2]:
        raise ValueError("Alpha mask dimensions do not match image.")
    if not opaque.any():
        return Image.fromarray(rgb.astype(np.uint8))
    # Use a common luminance pivot to avoid per-channel contrast shifts.
    luma_weights = np.array([0.299, 0.587, 0.114])
    luma = rgb @ luma_weights
    pivot = float(luma[opaque].mean())
    graded = pivot + (rgb - pivot) * RGB_CONTRAST
    gray = graded @ luma_weights
    graded = gray[..., None] + (graded - gray[..., None]) * RGB_SATURATION
    graded = np.clip(graded, 0, 255)
    # Unsharp luminance on the actual game grid, not the full-size source.
    # Avoid using non-opaque neighbors in the local average.
    gray = graded @ luma_weights
    height, width = gray.shape
    padded = np.pad(gray * opaque, 1, mode="edge")
    valid = np.pad(opaque.astype(np.float64), 1, mode="edge")
    total = np.zeros_like(gray)
    count = np.zeros_like(gray)
    for dy in range(3):
        for dx in range(3):
            weight = (2 if dy == 1 else 1) * (2 if dx == 1 else 1)
            total += weight * padded[dy:dy + height, dx:dx + width]
            count += weight * valid[dy:dy + height, dx:dx + width]
    blurred = np.divide(total, count, out=gray.copy(), where=count > 0)
    detail = np.clip((gray - blurred) * RGB_SHARPEN_STRENGTH,
                     -RGB_SHARPEN_LIMIT, RGB_SHARPEN_LIMIT)
    graded = np.clip(graded + detail[..., None], 0, 255)
    # Keep original pure black and white and all non-opaque cells unchanged.
    editable = opaque & ~np.all(rgb == 255, axis=2) & ~np.all(rgb == 0, axis=2)
    output = np.where(editable[..., None], graded, rgb)
    return Image.fromarray(np.rint(output).astype(np.uint8))


def quantize_rgb(image, palette, alpha_mask=None):
    """Enhanced sRGB Euclidean matching (no OKLab and no dithering)."""
    palette_rgb, _ = _palette_arrays(palette)
    enhanced = enhance_rgb(image, alpha_mask=alpha_mask)
    source = np.asarray(enhanced, dtype=np.int32)
    flat = source.reshape(-1, 3)
    candidates = palette_rgb.astype(np.int32)
    indices = np.empty(len(flat), dtype=np.intp)
    for start in range(0, len(flat), 512):
        diff = flat[start:start + 512, None, :] - candidates[None, :, :]
        indices[start:start + 512] = np.argmin(np.sum(diff * diff, axis=2), axis=1)
    return Image.fromarray(palette_rgb[indices].reshape(source.shape))


def build_edge_map(source_lab, active):
    """Maximum local perceptual contrast, ignoring transparent neighbors."""
    edges = np.zeros(active.shape, dtype=np.float64)
    horizontal = np.linalg.norm(source_lab[:, 1:] - source_lab[:, :-1], axis=2)
    horizontal *= active[:, 1:] & active[:, :-1]
    edges[:, 1:] = np.maximum(edges[:, 1:], horizontal)
    edges[:, :-1] = np.maximum(edges[:, :-1], horizontal)
    vertical = np.linalg.norm(source_lab[1:] - source_lab[:-1], axis=2)
    vertical *= active[1:] & active[:-1]
    edges[1:] = np.maximum(edges[1:], vertical)
    edges[:-1] = np.maximum(edges[:-1], vertical)
    return edges


def diffusion_gate(contrast):
    return 1.0 - np.clip((contrast - DIFFUSION_EDGE_LOW) /
                         (DIFFUSION_EDGE_HIGH - DIFFUSION_EDGE_LOW), 0.0, 1.0)


def quantize_adaptive(image, palette, alpha_mask=None):
    """Serpentine Floyd-Steinberg diffusion, gated by original OKLab edges."""
    if not (0 <= DIFFUSION_STRENGTH <= 1 and
            0 <= DIFFUSION_EDGE_LOW < DIFFUSION_EDGE_HIGH and
            DIFFUSION_ERROR_LIMIT > 0):
        raise ValueError("Invalid adaptive diffusion settings.")
    source_rgb = np.asarray(image.convert("RGB"))
    source_lab = rgb_to_oklab(source_rgb)
    palette_rgb, palette_lab = _palette_arrays(palette)
    height, width = source_rgb.shape[:2]
    active = (np.ones((height, width), dtype=bool) if alpha_mask is None
              else np.asarray(alpha_mask) >= 20)
    if active.shape != (height, width):
        raise ValueError("Alpha mask dimensions do not match image.")
    gates = diffusion_gate(build_edge_map(source_lab, active))
    work = source_lab.copy()
    output = np.empty_like(source_rgb)
    output[:] = palette_rgb[nearest_oklab_index(rgb_to_oklab(BACKGROUND_RGB), palette_lab)]

    for y in range(height):
        direction = 1 if y % 2 == 0 else -1
        columns = range(width) if direction == 1 else range(width - 1, -1, -1)
        for x in columns:
            if not active[y, x]:
                continue
            target = work[y, x]
            index = nearest_oklab_index(target, palette_lab)
            output[y, x] = palette_rgb[index]
            error = target - palette_lab[index]
            magnitude = np.linalg.norm(error)
            if magnitude > DIFFUSION_ERROR_LIMIT:
                error *= DIFFUSION_ERROR_LIMIT / magnitude
            error *= DIFFUSION_STRENGTH
            source_gate = gates[y, x]
            if source_gate <= 0 or DIFFUSION_STRENGTH == 0:
                continue
            for nx, ny, weight in (
                (x + direction, y, 7 / 16),
                (x - direction, y + 1, 3 / 16),
                (x, y + 1, 5 / 16),
                (x + direction, y + 1, 1 / 16),
            ):
                if not (0 <= nx < width and 0 <= ny < height and active[ny, nx]):
                    continue
                contrast = np.linalg.norm(source_lab[y, x] - source_lab[ny, nx])
                gate = min(source_gate, gates[ny, nx], float(diffusion_gate(contrast)))
                work[ny, nx] += error * weight * gate
    return Image.fromarray(output)


def map_image_to_palette(image, palette, mode=DEFAULT_IMAGE_MODE, *, alpha_mask=None):
    if mode == "oklab":
        return quantize_oklab(image, palette)
    if mode == "dark":
        return quantize_oklab(image.convert("L").convert("RGB"), palette)
    if mode == "adaptive":
        return quantize_adaptive(image, palette, alpha_mask=alpha_mask)
    if mode == "rgb":
        return quantize_rgb(image, palette, alpha_mask=alpha_mask)
    raise ValueError(f"Unsupported palette mode: {mode}")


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


def prepare_image(image_path, grid, colors, palette=None, *,
                  mode=DEFAULT_IMAGE_MODE, remove_edge_white=True):
    """Prepare a faithful full-frame image using the selected fixed-palette mode.

    `colors` is retained for compatibility with the original CLI signature.
    """
    if palette is None or len(palette) == 0:
        raise ValueError("A calibrated game palette is required.")
    if grid <= 0:
        raise ValueError("Grid size must be positive.")
    with Image.open(image_path) as image:
        source = image.convert("RGBA")
    if remove_edge_white:
        source = knock_out_edge_white(source)
    source = crop_content(source)
    resized = ImageOps.contain(source, (grid, grid), Image.Resampling.LANCZOS)
    canvas_rgba = Image.new("RGBA", (grid, grid), (255, 255, 255, 0))
    canvas_rgba.paste(resized, ((grid - resized.width) // 2, (grid - resized.height) // 2))
    alpha_mask = canvas_rgba.getchannel("A")
    background = Image.new("RGBA", (grid, grid), BACKGROUND_RGB + (255,))
    composed = Image.alpha_composite(background, canvas_rgba).convert("RGB")
    quantized_rgb = map_image_to_palette(composed, palette, mode=mode, alpha_mask=alpha_mask)
    if not set(quantized_rgb.getdata()).issubset(set(map(tuple, palette))):
        raise ValueError("Quantization produced a color outside the game palette.")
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
