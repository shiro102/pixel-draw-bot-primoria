"""Read and rewrite a Primoria DrawPixel autosave.

The file is a .NET BinaryFormatter stream. Pixel bytes are one RGBA mip
chain, largest level first. Empty cells are four zero bytes. This module
replaces that chain and leaves the rest of the file alone.
"""
import struct
from pathlib import Path

from PIL import Image, ImageOps


CLASS_NAME = "Durango.UI.DrawPixelGroup+AutoSaveData"
ASSEMBLY_NAME = (
    "Assembly-CSharp, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
)
DRAWPIXEL_DIR = r"D:\Games\Primoria\AppData\DrawPixel"

_INT32 = 8
_BYTE = 2
_PRIM_SIZE = {
    1: 1, 2: 1, 3: 2, 5: 16, 6: 8, 7: 2, 8: 4, 9: 8,
    10: 1, 11: 4, 12: 8, 13: 8, 14: 2, 15: 4, 16: 8,
}


class CanvasSaveError(Exception):
    """The file is not a drawing this tool can rewrite."""


class CanvasSave:
    """Width, height, entity id, and the pixel bytes inside one save."""

    def __init__(self, width, height, entity_id, pixel_offset, pixels):
        self.width = width
        self.height = height
        self.entity_id = entity_id
        self.pixel_offset = pixel_offset
        self.pixels = pixels

    @property
    def pixel_length(self):
        return len(self.pixels)


def mip_chain_size(size):
    """Byte length of every mip from `size` down to 1×1, RGBA."""
    total = 0
    side = size
    while side >= 1:
        total += side * side * 4
        if side == 1:
            break
        side //= 2
    return total


def build_mip_chain(level0, size):
    """Repeat a 2×2 box filter. Each channel is the sum divided by 4."""
    expected = size * size * 4
    if len(level0) != expected:
        raise CanvasSaveError("The top image is not {0} by {0}.".format(size))
    parts = [bytes(level0)]
    current = bytes(level0)
    side = size
    while side > 1:
        half = side // 2
        nxt = bytearray(half * half * 4)
        for y in range(half):
            for x in range(half):
                total = [0, 0, 0, 0]
                for dy in (0, 1):
                    for dx in (0, 1):
                        start = ((y * 2 + dy) * side + (x * 2 + dx)) * 4
                        for channel in range(4):
                            total[channel] += current[start + channel]
                dest = (y * half + x) * 4
                for channel in range(4):
                    nxt[dest + channel] = total[channel] // 4
        current = bytes(nxt)
        parts.append(current)
        side = half
    return b"".join(parts)


def fit_image(image, size, *, flip=True, smooth=False):
    """Fit `image` on a square canvas. Transparent pixels stay empty.

    `flip` stores row 0 at the bottom, which is Unity's first row, so the
    top of the picture stays on top of the canvas.

    `smooth` (mode 4) follows inject_drawpixel.py: honor the photo's
    rotation, center-crop to a square, and shrink with Lanczos so edges
    blend instead of staircasing.
    """
    if smooth:
        source = ImageOps.exif_transpose(image).convert("RGBA")
        fitted = ImageOps.fit(
            source, (size, size), Image.LANCZOS, centering=(0.5, 0.5)
        )
    elif image.width == size and image.height == size:
        fitted = image.convert("RGBA")
    else:
        source = image.convert("RGBA")
        scale = min(size / source.width, size / source.height)
        width = min(size, max(1, int(round(source.width * scale))))
        height = min(size, max(1, int(round(source.height * scale))))
        resized = source.resize((width, height), Image.NEAREST)
        fitted = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        left = (size - width) // 2
        top = (size - height) // 2
        fitted.paste(resized, (left, top))
    if flip:
        fitted = fitted.transpose(Image.FLIP_TOP_BOTTOM)
    raw = fitted.tobytes()
    out = bytearray(raw)
    for start in range(0, len(out), 4):
        if out[start + 3] == 0:
            out[start:start + 4] = b"\x00\x00\x00\x00"
    return bytes(out)


def display_image(level0, size, *, flip):
    """Turn stored rows into a picture whose top row is the canvas top."""
    image = Image.frombytes("RGBA", (size, size), bytes(level0))
    if flip:
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
    return image


def _power_of_two(value):
    return value > 0 and value & (value - 1) == 0


def _write_string(text):
    raw = text.encode("utf-8")
    length = len(raw)
    out = bytearray()
    while length >= 0x80:
        out.append((length & 0x7F) | 0x80)
        length >>= 7
    out.append(length)
    out += raw
    return bytes(out)


def _read_string(data, index):
    length = 0
    shift = 0
    while True:
        byte = data[index]
        index += 1
        length |= (byte & 0x7F) << shift
        if byte < 0x80:
            break
        shift += 7
        if shift > 28:
            raise CanvasSaveError("The file has a broken string.")
    text = data[index:index + length].decode("utf-8")
    return text, index + length


class _Reader:
    """Walk one BinaryFormatter stream and keep the drawing fields."""

    def __init__(self, data):
        self.data = data
        self.index = 0
        self.width = None
        self.height = None
        self.entity_id = None
        self.class_name = None
        self.pixel_offset = None
        self.pixels = None

    def byte(self):
        value = self.data[self.index]
        self.index += 1
        return value

    def int32(self):
        value = struct.unpack_from("<i", self.data, self.index)[0]
        self.index += 4
        return value

    def text(self):
        value, self.index = _read_string(self.data, self.index)
        return value

    def extra(self, binary_type):
        if binary_type == 0:
            return self.byte()
        if binary_type == 3:
            return self.text()
        if binary_type == 4:
            name = self.text()
            library = self.int32()
            return (name, library)
        if binary_type == 7:
            return self.byte()
        return None

    def member_value(self, name, binary_type, info):
        if binary_type == 0:
            size = _PRIM_SIZE[info]
            raw = self.data[self.index:self.index + size]
            self.index += size
            if info == _INT32 and name == "Width":
                self.width = struct.unpack("<i", raw)[0]
            elif info == _INT32 and name == "Height":
                self.height = struct.unpack("<i", raw)[0]
            return
        self.record()
        return

    def record(self):
        kind = self.byte()
        if kind == 0:
            self.index += 16
            return
        if kind == 6:
            self.int32()
            text = self.text()
            if self.entity_id is None:
                self.entity_id = text
            return
        if kind == 9:
            self.int32()
            return
        if kind == 10:
            return
        if kind == 11:
            return "end"
        if kind == 12:
            self.int32()
            self.text()
            return
        if kind == 13:
            self.byte()
            return
        if kind == 14:
            self.int32()
            return
        if kind in (4, 5):
            self.int32()
            name = self.text()
            count = self.int32()
            members = [self.text() for _ in range(count)]
            types = [self.byte() for _ in range(count)]
            infos = [self.extra(binary_type) for binary_type in types]
            if kind == 5:
                self.int32()
            if name == CLASS_NAME:
                self.class_name = name
            for member, binary_type, info in zip(members, types, infos):
                self.member_value(member, binary_type, info)
            return
        if kind == 7:
            self.int32()
            array_type = self.byte()
            rank = self.int32()
            lengths = [self.int32() for _ in range(rank)]
            if array_type in (3, 4, 5):
                for _ in range(rank):
                    self.int32()
            binary_type = self.byte()
            info = self.extra(binary_type)
            count = 1
            for length in lengths:
                count *= length
            if binary_type == 0:
                self.index += _PRIM_SIZE[info] * count
            else:
                for _ in range(count):
                    self.record()
            return
        if kind == 15:
            self.int32()
            length = self.int32()
            primitive = self.byte()
            if (
                primitive == _BYTE
                and self.width
                and length == mip_chain_size(self.width)
            ):
                self.pixel_offset = self.index
                self.pixels = self.data[self.index:self.index + length]
            self.index += _PRIM_SIZE[primitive] * length
            return
        if kind == 16:
            self.int32()
            length = self.int32()
            for _ in range(length):
                self.record()
            return
        raise CanvasSaveError("The file is not a drawing save.")


def read_save(data):
    """Return the drawing stored in one autosave."""
    reader = _Reader(data)
    try:
        while reader.index < len(data):
            if reader.record() == "end":
                break
    except (IndexError, UnicodeDecodeError, struct.error, KeyError) as exc:
        raise CanvasSaveError("The file is not a drawing save.") from exc
    if reader.class_name != CLASS_NAME:
        raise CanvasSaveError("The file is not a drawing save.")
    if reader.pixels is None or reader.entity_id is None:
        raise CanvasSaveError("The file is not a drawing save.")
    if reader.width != reader.height or not _power_of_two(reader.width):
        raise CanvasSaveError("The canvas size is not supported.")
    if len(reader.pixels) != mip_chain_size(reader.width):
        raise CanvasSaveError("The pixel data does not match the canvas size.")
    if reader.index != len(data):
        raise CanvasSaveError("The file is not a drawing save.")
    return CanvasSave(
        reader.width,
        reader.height,
        reader.entity_id,
        reader.pixel_offset,
        reader.pixels,
    )


def build_save(width, height, entity_id, pixels):
    """Build one autosave. Tests use this; the game files are only patched."""
    if len(pixels) != mip_chain_size(width):
        raise CanvasSaveError("The pixel data does not match the canvas size.")
    body = bytearray()
    body += struct.pack("<Biiii", 0, 1, -1, 1, 0)
    body += bytes([0x0C]) + struct.pack("<i", 2) + _write_string(ASSEMBLY_NAME)
    body += bytes([0x05]) + struct.pack("<i", 1) + _write_string(CLASS_NAME)
    body += struct.pack("<i", 5)
    for name in ("Pixels", "Width", "Height", "EntityId", "DrawnSource"):
        body += _write_string(name)
    body += bytes([0x03, 0x00, 0x00, 0x01, 0x01])
    body += _write_string("System.Byte[][]")
    body += bytes([_INT32, _INT32])
    body += struct.pack("<i", 2)
    body += bytes([0x09]) + struct.pack("<i", 3)
    body += struct.pack("<ii", width, height)
    body += bytes([0x06]) + struct.pack("<i", 4) + _write_string(entity_id)
    body += bytes([0x0A])
    body += bytes([0x07]) + struct.pack("<i", 3) + bytes([0x01])
    body += struct.pack("<ii", 1, 1)
    body += bytes([0x07, _BYTE, 0x09]) + struct.pack("<i", 5)
    body += bytes([0x0F]) + struct.pack("<i", 5) + struct.pack("<i", len(pixels))
    body += bytes([_BYTE]) + bytes(pixels) + bytes([0x0B])
    return bytes(body)


def replace_pixels(data, pixels):
    """Return a copy of `data` with the mip chain swapped."""
    info = read_save(data)
    if len(pixels) != info.pixel_length:
        raise CanvasSaveError("The pixel data does not match the canvas size.")
    out = bytearray(data)
    out[info.pixel_offset:info.pixel_offset + info.pixel_length] = pixels
    return bytes(out)


def render_injection(save_path, image, *, flip=True, smooth=False):
    """Fit `image` onto the save's canvas and build the mip chain."""
    info = read_save(Path(save_path).read_bytes())
    level0 = fit_image(image, info.width, flip=flip, smooth=smooth)
    return info, level0, build_mip_chain(level0, info.width)


def resolve_drawpixel_dir(text):
    """Find the DrawPixel folder from what the user typed, or return None.

    Accepts the DrawPixel folder itself, the AppData folder, or the
    Primoria folder. Surrounding quotes are ignored.
    """
    cleaned = str(text).strip().strip('"').strip("'").strip()
    if not cleaned:
        return None
    base = Path(cleaned)
    candidates = []
    if base.name.lower() == "drawpixel":
        candidates.append(base)
    candidates.append(base / "DrawPixel")
    candidates.append(base / "AppData" / "DrawPixel")
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return None


def latest_save(folder, grid):
    """The most recently changed drawing of this canvas size, or None."""
    saves = list_saves(folder, grid)
    if not saves:
        return None
    return max(saves, key=lambda item: item[0].stat().st_mtime)


def list_saves(folder, grid):
    """Drawings in `folder` whose canvas is `grid` by `grid`."""
    found = []
    for path in sorted(Path(folder).iterdir(), key=lambda item: item.name):
        # Drawing files have no extension. Backups and copies do.
        if not path.is_file() or "." in path.name:
            continue
        try:
            info = read_save(path.read_bytes())
        except (CanvasSaveError, OSError):
            continue
        if info.width == grid and info.height == grid:
            found.append((path, info))
    return found


def commit_save(save_path, pixels):
    """Back up the save, then replace its pixels. Returns the backup path.

    An earlier backup is never replaced: the next free name is used.
    """
    save_path = Path(save_path)
    original = save_path.read_bytes()
    updated = replace_pixels(original, pixels)
    backup = Path(str(save_path) + ".bak")
    number = 1
    while backup.exists():
        backup = Path("{}.bak{}".format(save_path, number))
        number += 1
    backup.write_bytes(original)
    temporary = save_path.with_name(save_path.name + ".tmp")
    temporary.write_bytes(updated)
    temporary.replace(save_path)
    return backup


def write_preview(level0, size, preview_path, *, flip, scale=1):
    """Write the canvas top-up, with empty cells left transparent.

    `scale` enlarges each cell with nearest-neighbor so the pixels stay sharp.
    """
    path = Path(preview_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image = display_image(level0, size, flip=flip)
    if scale > 1:
        image = image.resize((size * scale, size * scale), Image.NEAREST)
    image.save(path)
