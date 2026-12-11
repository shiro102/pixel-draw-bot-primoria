"""Windows DPI setup, pyautogui, and mouse-position capture.

DPI awareness is enabled before pyautogui is imported. Pyautogui reads the
process DPI mode at import time, and screenshots must use that same space.
"""
import ctypes
import time
from types import SimpleNamespace

from drawbot.config import CLICK_DELAY, COUNTDOWN
from drawbot.console import ask, say
from drawbot.i18n import t


def enable_dpi_awareness():
    """Keep mouse coordinates and screenshot pixels in the same space."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


enable_dpi_awareness()

import pyautogui as pg

pg.FAILSAFE = True
pg.PAUSE = CLICK_DELAY


def capture_position(message, countdown=COUNTDOWN, keep_box=False):
    from drawbot import overlay

    # Corner captures leave the red rectangle up so it stays visible while the
    # two corners are marked again. Other captures clear it before the countdown.
    if not keep_box:
        overlay.hide_canvas_box()
    crosshair = overlay.start_crosshair()
    try:
        ask(t("capture_ask", message=message))
        for i in range(countdown, 0, -1):
            say("wait", t("reading_spot", i=i))
            time.sleep(1)
        pos = pg.position()
    finally:
        if crosshair is not None:
            crosshair.close()
    say("ok", t("got_it"))
    return pos


def grid_from_canvas_corners(top_left, bottom_right, grid):
    """Outer canvas corners to the center of cell (0, 0) and the cell step.

    The span covers `grid` cells. Clicks stay half a cell in from each corner.
    """
    step_x = (bottom_right.x - top_left.x) / grid
    step_y = (bottom_right.y - top_left.y) / grid
    origin = SimpleNamespace(
        x=top_left.x + step_x / 2,
        y=top_left.y + step_y / 2,
    )
    return origin, step_x, step_y


def virtual_screen_bounds():
    """Desktop rectangle across every monitor. The origin can be negative."""
    user32 = ctypes.windll.user32
    origin_x = user32.GetSystemMetrics(76)  # SM_XVIRTUALSCREEN
    origin_y = user32.GetSystemMetrics(77)  # SM_YVIRTUALSCREEN
    width = user32.GetSystemMetrics(78)     # SM_CXVIRTUALSCREEN
    height = user32.GetSystemMetrics(79)    # SM_CYVIRTUALSCREEN
    return origin_x, origin_y, origin_x + width, origin_y + height


# Virtual-key code for the Q key (Windows).
_VK_Q = 0x51


def esc_pressed():
    """Return True if Q is currently held down (global, no focus needed)."""
    return bool(ctypes.windll.user32.GetAsyncKeyState(_VK_Q) & 0x8000)
