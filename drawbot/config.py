"""Settings for the canvas, palette capture, and mouse timing."""

# Pixel size of the hex table for each game-window size.
# The photo starts above and left of the corner you hover, so the outer hexes
# are not cut off by the edge of the capture. 2560x1440 is the 1920x1080
# table scaled by 4/3, which is how that window grows.
SCREEN_OPTIONS = ((1920, 1080), (2560, 1440))
DEFAULT_SCREEN = (1920, 1080)
# hex_depth is how far the color list extends below the corner you hover.
# The photo is taller than that, especially at 2560x1440, so a drag aimed at
# the bottom of the photo starts below the picker.
_PALETTE_FOR_SCREEN = {
    (1920, 1080): {"margin_x": 56, "margin_y": 48, "width": 500, "height": 640, "drag_step": 120, "hex_depth": 592},
    (2560, 1440): {"margin_x": 75, "margin_y": 64, "width": 667, "height": 853, "drag_step": 160, "hex_depth": 592},
}
active_screen = DEFAULT_SCREEN


def use_screen(width, height):
    """Remember the game-window size chosen at the start of the run."""
    global active_screen
    active_screen = (width, height)


def palette_capture_size():
    """Margin and photo size for the color table at the chosen screen size."""
    screen = _PALETTE_FOR_SCREEN[active_screen]
    return screen["margin_x"], screen["margin_y"], screen["width"], screen["height"]


def drag_step():
    """How far to drag the color list at the chosen screen size."""
    return _PALETTE_FOR_SCREEN[active_screen]["drag_step"]


def hex_depth():
    """How far the color list extends below the hovered corner."""
    return _PALETTE_FOR_SCREEN[active_screen]["hex_depth"]


def chosen_screen():
    """Width and height of the game window chosen for this run."""
    return active_screen


GRID_OPTIONS = (16, 32, 64, 128)
DEFAULT_GRID = 128
# Total canvas span in screen pixels at 110% height scale.
# A 128 grid measures about 6.0 px per cell (span = 768 px). The canvas keeps
# that on-screen size for both game-window sizes.
_CANVAS_SPAN_110 = {
    (1920, 1080): 768.0,   # 6.0 px/cell × 128
    (2560, 1440): 768.0,   # 6.0 px/cell × 128
}
IDEAL_STEP_TOLERANCE = 0.12


def ideal_square_step(grid=None, screen=None):
    """Expected on-screen step at 110% height scale for this window and grid."""
    grid = grid if grid is not None else DEFAULT_GRID
    screen = screen if screen is not None else chosen_screen()
    span = _CANVAS_SPAN_110[screen]
    return span / grid


def step_near_ideal(step_x, step_y, ideal=None, grid=None, screen=None):
    """True when both steps are close to the 110% reference size."""
    if ideal is None:
        ideal = ideal_square_step(grid=grid, screen=screen)
    limit = max(ideal * IDEAL_STEP_TOLERANCE, 0.05)
    return abs(step_x - ideal) <= limit and abs(step_y - ideal) <= limit
COLORS = 24                # used only if you skip automatic palette picking
IMAGES_DIR = "images"
IMAGE_PATH = "images/drawing.png"  # input image
PREVIEW_DIR = "images/preview"
PREVIEW_PATH = "images/preview/preview.png"
PALETTE_PREVIEW_PATH = "images/palette/palette_preview.png"
PALETTE_CAPTURE_DEBUG_PATH = "images/palette/palette_capture_debug.png"
PALETTE_FILE = "palette_colors.csv"  # fixed picker colors, so extraction can be skipped
CLICK_DELAY = 0.03         # mouse pause between clicks
COUNTDOWN = 5              # seconds before reading a mouse position
COLOR_SELECT_TIME = 3      # time for you to manually pick a color in-game
SWATCH_CLICK_DELAY = 0.2   # pause after clicking a palette swatch
MIN_SWATCHES = 20          # the Primoria palette has about 33 hexes
SCROLL_MATCH = 8           # per-channel tolerance when collecting the palette, so neighbors stay separate
MAX_SCROLL_STEPS = 24      # how far the picker can move before we stop
# Background handling
BACKGROUND_RGB = (255, 255, 255)  # assumed empty background
SKIP_BACKGROUND = True            # True = don't draw background-colored pixels

# Conservative input timing. Increase these if the game misses cells.
PAINT_PRESS_TIME = 0.045
PAINT_SETTLE_TIME = 0.045
SWATCH_MAX_CHANNEL_ERROR = 8
PAINT_AUDIT_PATH = "images/paint_audit.csv"
PAINT_CAPTURE_PATH = "images/paint_capture.png"

# Image quantization modes
IMAGE_MODES = ("dark", "oklab", "adaptive", "rgb")
DEFAULT_IMAGE_MODE = "oklab"
OKLAB_LIGHTNESS_WEIGHT = 1.15
DIFFUSION_STRENGTH = 0.85
DIFFUSION_EDGE_LOW = 0.025
DIFFUSION_EDGE_HIGH = 0.10
DIFFUSION_ERROR_LIMIT = 0.12

# Enhanced RGB mode only. Set contrast/saturation to 1.0 and sharpening
# strength to 0.0 for unmodified nearest-RGB matching.
RGB_CONTRAST = 1.12
RGB_SATURATION = 1.08
RGB_SHARPEN_STRENGTH = 0.65
RGB_SHARPEN_LIMIT = 12.0  # maximum luminance adjustment, in 8-bit units
