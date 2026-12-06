"""Windows DPI setup, pyautogui, and mouse-position capture.

DPI awareness is enabled before pyautogui is imported. Pyautogui reads the
process DPI mode at import time, and screenshots must use that same space.
"""
import ctypes
import time

from drawbot.config import CLICK_DELAY, COUNTDOWN
from drawbot.console import ask, say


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


def capture_position(message, countdown=COUNTDOWN):
    ask(f"{message} Press Enter, then move the mouse if you need to.")
    for i in range(countdown, 0, -1):
        say("wait", f"Reading the spot in {i}...")
        time.sleep(1)

    pos = pg.position()
    say("ok", "Got it.")
    return pos


def compute_grid_steps(top_left, bottom_right, grid):
    step_x = (bottom_right.x - top_left.x) / (grid - 1)
    step_y = (bottom_right.y - top_left.y) / (grid - 1)
    return step_x, step_y


def virtual_screen_bounds():
    """Desktop rectangle across every monitor. The origin can be negative."""
    user32 = ctypes.windll.user32
    origin_x = user32.GetSystemMetrics(76)  # SM_XVIRTUALSCREEN
    origin_y = user32.GetSystemMetrics(77)  # SM_YVIRTUALSCREEN
    width = user32.GetSystemMetrics(78)     # SM_CXVIRTUALSCREEN
    height = user32.GetSystemMetrics(79)    # SM_CYVIRTUALSCREEN
    return origin_x, origin_y, origin_x + width, origin_y + height
