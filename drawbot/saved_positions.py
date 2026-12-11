"""Remember the screen size, canvas corners, and palette corner between runs."""
import json
from types import SimpleNamespace

SAVED_POSITIONS_FILE = "saved_positions.json"


def _point(value):
    x, y = value
    return [int(x), int(y)]


def load_positions(path=SAVED_POSITIONS_FILE):
    """Return a dict with screen, top_left, bottom_right and palette_box, or None."""
    try:
        with open(path, encoding="utf-8") as handle:
            raw = json.load(handle)
        screen = tuple(int(v) for v in raw["screen"])
        top_left = tuple(int(v) for v in raw["top_left"])
        bottom_right = tuple(int(v) for v in raw["bottom_right"])
        box = raw.get("palette_box")
        palette_box = tuple(int(v) for v in box) if box else None
        if len(screen) != 2 or len(top_left) != 2 or len(bottom_right) != 2:
            return None
        if palette_box is not None and len(palette_box) != 4:
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return {
        "screen": screen,
        "top_left": top_left,
        "bottom_right": bottom_right,
        "palette_box": palette_box,
    }


def save_positions(screen, top_left, bottom_right, palette_box=None, path=SAVED_POSITIONS_FILE):
    """Write the positions. Failure to write never stops a run."""
    data = {
        "screen": [int(screen[0]), int(screen[1])],
        "top_left": _point((top_left.x, top_left.y)),
        "bottom_right": _point((bottom_right.x, bottom_right.y)),
        "palette_box": [int(v) for v in palette_box] if palette_box else None,
    }
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        return True
    except OSError:
        return False


def as_point(pair):
    """A saved [x, y] pair as an object with .x and .y, like a mouse position."""
    return SimpleNamespace(x=pair[0], y=pair[1])


SETTINGS_FILE = "saved_settings.json"


def load_drawpixel_dir(path=SETTINGS_FILE):
    """The DrawPixel folder used last time, or None."""
    try:
        with open(path, encoding="utf-8") as handle:
            value = json.load(handle).get("drawpixel_dir")
    except (OSError, ValueError, AttributeError):
        return None
    return value if isinstance(value, str) and value else None


def save_drawpixel_dir(folder, path=SETTINGS_FILE):
    """Remember the DrawPixel folder. Failure to write never stops a run."""
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"drawpixel_dir": str(folder)}, handle, indent=2)
        return True
    except OSError:
        return False
