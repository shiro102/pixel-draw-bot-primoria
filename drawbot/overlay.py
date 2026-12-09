"""A thin red outline around the canvas corners. Clicks pass through it."""
import ctypes
import tkinter as tk

# WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
_CLICK_THROUGH = 0x00080000 | 0x00000020 | 0x00000080
_GWL_EXSTYLE = -20
_KEY_COLOR = "magenta"

_current = None


def _xy(point):
    if hasattr(point, "x"):
        return float(point.x), float(point.y)
    return float(point[0]), float(point[1])


def canvas_box_window(top_left, bottom_right):
    """Place a window so a 1px outline lies on the two canvas corners.

    One pixel of padding keeps that stroke inside the window.
    """
    x0, y0 = _xy(top_left)
    x1, y1 = _xy(bottom_right)
    left = int(round(min(x0, x1)))
    top = int(round(min(y0, y1)))
    right = int(round(max(x0, x1)))
    bottom = int(round(max(y0, y1)))
    span_x = max(right - left, 1)
    span_y = max(bottom - top, 1)
    pad = 1
    return {
        "left": left - pad,
        "top": top - pad,
        "width": span_x + pad * 2,
        "height": span_y + pad * 2,
        "outline": (pad, pad, pad + span_x, pad + span_y),
    }


def _extended_style(hwnd):
    user32 = ctypes.windll.user32
    get_ptr = getattr(user32, "GetWindowLongPtrW", None)
    if get_ptr is not None:
        get_ptr.restype = ctypes.c_ssize_t
        get_ptr.argtypes = [ctypes.c_void_p, ctypes.c_int]
        return get_ptr(hwnd, _GWL_EXSTYLE)
    return user32.GetWindowLongW(hwnd, _GWL_EXSTYLE)


def _make_click_through(hwnd):
    """Let clicks pass through, and key out the magenta fill."""
    user32 = ctypes.windll.user32
    style = _extended_style(hwnd) | _CLICK_THROUGH
    set_ptr = getattr(user32, "SetWindowLongPtrW", None)
    if set_ptr is not None:
        set_ptr.restype = ctypes.c_ssize_t
        set_ptr.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
        set_ptr(hwnd, _GWL_EXSTYLE, style)
    else:
        user32.SetWindowLongW(hwnd, _GWL_EXSTYLE, style)
    # COLORREF magenta. Changing the extended style clears Tk's color key.
    user32.SetLayeredWindowAttributes(hwnd, 0x00FF00FF, 0, 0x1)


class _RedBox:
    """Topmost red rectangle. It is drawn once and needs no event loop."""

    def __init__(self, window):
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-transparentcolor", _KEY_COLOR)
        root.configure(bg=_KEY_COLOR)
        root.geometry(
            f"{window['width']}x{window['height']}"
            f"{window['left']:+d}{window['top']:+d}"
        )
        canvas = tk.Canvas(
            root,
            width=window["width"],
            height=window["height"],
            bg=_KEY_COLOR,
            highlightthickness=0,
            bd=0,
        )
        canvas.pack()
        canvas.create_rectangle(*window["outline"], outline="red", width=1)
        root.update_idletasks()
        root.update()
        self.hwnd = root.winfo_id()
        parent = ctypes.windll.user32.GetParent(self.hwnd)
        _make_click_through(parent or self.hwnd)
        if parent:
            self.hwnd = parent
        root.lift()
        root.update()
        self._root = root

    def close(self):
        root = self._root
        self._root = None
        if root is not None:
            root.destroy()


def show_canvas_box(top_left, bottom_right):
    """Draw the canvas rectangle. A later show or hide removes it."""
    global _current
    hide_canvas_box()
    try:
        _current = _RedBox(canvas_box_window(top_left, bottom_right))
    except Exception:
        _current = None
    return _current


def hide_canvas_box():
    """Remove the outline if one is showing."""
    global _current
    overlay = _current
    _current = None
    if overlay is not None:
        overlay.close()
