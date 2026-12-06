"""Colored tags for each line of a run. No extra install."""
import ctypes
import sys

_LABELS = {
    "step": "Step",
    "ask": "Ask",
    "wait": "Wait",
    "ok": "Ok",
    "draw": "Draw",
    "hint": "Hint",
    "warn": "Warning",
    "problem": "Problem",
}

_COLORS = {
    "step": "36",
    "ask": "33",
    "wait": "34",
    "ok": "32",
    "draw": "35",
    "hint": "90",
    "warn": "91",
    "problem": "31",
}

_ANSI = False


def _enable_color():
    """Turn on console color. Redirected output stays plain text."""
    global _ANSI
    if not sys.stdout.isatty():
        return
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint()
        if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            return
        # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        if not kernel.SetConsoleMode(handle, mode.value | 0x0004):
            return
    _ANSI = True


_enable_color()


def _paint(kind, text, rgb=None):
    label = _LABELS[kind]
    tag = f"[ {label} ]"
    if not _ANSI:
        return f"{tag} {text}"
    painted_tag = f"\033[{_COLORS[kind]}m{tag}\033[0m"
    if kind == "draw" and rgb is not None:
        red, green, blue = (int(channel) for channel in rgb[:3])
        painted_text = f"\033[38;2;{red};{green};{blue}m{text}\033[0m"
        return f"{painted_tag} {painted_text}"
    return f"{painted_tag} {text}"


def say(kind, text, *, gap=False, rgb=None):
    """Print text with a tag. A blank line comes before a new stage, a warning, or a problem."""
    if gap or kind in ("warn", "problem"):
        print()
    for line in str(text).splitlines() or [""]:
        print(_paint(kind, line, rgb=rgb))


def ask(text):
    """Ask on a tagged line and return the typed text with surrounding spaces removed.

    The color codes stay on their own line. Windows treats an Escape character
    inside input() as part of the answer, so a choice typed on that line is lost.
    """
    say("ask", text)
    return input("> ").strip()
