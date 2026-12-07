"""Find the canvas edge from two hovered cells and snap to the corner squares.

The hovered points are only seeds. The corner cells are half a square in from
the long straight borders of the grid, measured on a picture of that area.
"""

MIN_EDGE_FRACTION = 0.5
# A short stretch of cells close in color to the frame should not split one border.
GAP_FRACTION = 0.12
PITCH_TOLERANCE = 0.25
STRONG = 80


def _xy(point):
    if hasattr(point, "x"):
        return float(point.x), float(point.y)
    return float(point[0]), float(point[1])


def _fail(reason):
    return {"ok": False, "reason": reason}


def grab_region(top_left, bottom_right, screen_bounds, wider=False):
    """Screen box around both points, expanded outward and clipped to the desktop.

    The first photo uses 15% of the span, and at least 80px. A wider photo
    uses 45%, and at least 160px, for when the canvas edge was cut off.
    """
    x0, y0 = _xy(top_left)
    x1, y1 = _xy(bottom_right)
    left, top = min(x0, x1), min(y0, y1)
    right, bottom = max(x0, x1), max(y0, y1)
    span = max(right - left, bottom - top, 1)
    if wider:
        margin = max(span * 0.45, 160)
    else:
        margin = max(span * 0.15, 80)
    vx0, vy0, vx1, vy1 = screen_bounds
    box_left = max(vx0, int(round(left - margin)))
    box_top = max(vy0, int(round(top - margin)))
    box_right = min(vx1, int(round(right + margin)))
    box_bottom = min(vy1, int(round(bottom + margin)))
    if box_right <= box_left:
        box_right = min(vx1, box_left + 1)
    if box_bottom <= box_top:
        box_bottom = min(vy1, box_top + 1)
    return box_left, box_top, box_right, box_bottom


def _diff(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])


def _close_gaps(strong, max_gap):
    """Join strong pixels separated by a short weak stretch."""
    if max_gap <= 0:
        return strong
    closed = list(strong)
    index = 0
    while index < len(closed):
        if closed[index]:
            index += 1
            continue
        gap = index
        while index < len(closed) and not closed[index]:
            index += 1
        if index < len(closed) and gap > 0 and (index - gap) <= max_gap:
            for fill in range(gap, index):
                closed[fill] = True
    return closed


def _longest_run(strong, start, end, max_gap):
    """Length of the longest strong run that crosses the seed span."""
    strong = _close_gaps(strong, max_gap)
    best = 0
    run_start = None
    for index, flag in enumerate(strong):
        if flag:
            if run_start is None:
                run_start = index
            continue
        if run_start is not None:
            if run_start < end and index > start:
                best = max(best, index - run_start)
            run_start = None
    if run_start is not None and run_start < end and len(strong) > start:
        best = max(best, len(strong) - run_start)
    return best


def _border_candidates(strong_at, outward, span_start, span_end):
    """Long edges near the seed first, so the grid frame wins over yellow chrome."""
    outward = list(outward)
    if not outward:
        return []
    toward_smaller_index = outward[0] > outward[-1]
    span = max(span_end - span_start, 1)
    needed = MIN_EDGE_FRACTION * span
    max_gap = GAP_FRACTION * span
    best_run = 0
    qualifying = []
    for index in outward:
        run = _longest_run(strong_at(index), span_start, span_end, max_gap)
        if run < needed:
            continue
        qualifying.append((index, run))
        best_run = max(best_run, run)
    if not qualifying:
        return []
    cutoff = best_run * 0.85
    tied = [index for index, run in qualifying if run >= cutoff]
    if toward_smaller_index:
        tied.sort(reverse=True)
    else:
        tied.sort()
    # A handful keeps the square search fast on large screenshots.
    return tied[:6]


def _square_enough(side_w, side_h, grid, scale_x, scale_y):
    step_x = side_w / (grid * scale_x)
    step_y = side_h / (grid * scale_y)
    span_x = step_x * (grid - 1)
    span_y = step_y * (grid - 1)
    slack = min(step_x, step_y) / 2
    if slack <= 0:
        return False
    return abs(span_x - span_y) <= slack


def _pick_square_frame(pixels, lefts, rights, tops, bottoms, top_seed, bottom_seed, grid, scale_x, scale_y):
    """Choose borders that form a square and still contain both seeds."""
    best = None
    best_gap = None
    for left in lefts:
        for right in rights:
            if right <= left:
                continue
            for top in tops:
                for bottom in bottoms:
                    if bottom <= top:
                        continue
                    side_w = right - left
                    side_h = bottom - top
                    if not _square_enough(side_w, side_h, grid, scale_x, scale_y):
                        continue
                    cell_x = side_w / grid
                    cell_y = side_h / grid
                    pad_x = cell_x / 2
                    pad_y = cell_y / 2
                    if not _near_rect(top_seed, left, top, right, bottom, pad_x, pad_y):
                        continue
                    if not _near_rect(bottom_seed, left, top, right, bottom, pad_x, pad_y):
                        continue
                    mid_y = (top + bottom) // 2
                    mid_x = (left + right) // 2
                    pitch_x = _edge_positions(pixels, mid_y, left, right, horizontal=True)
                    pitch_y = _edge_positions(pixels, mid_x, top, bottom, horizontal=False)
                    if not _agrees(pitch_x, cell_x) or not _agrees(pitch_y, cell_y):
                        continue
                    step_x = side_w / (grid * scale_x)
                    step_y = side_h / (grid * scale_y)
                    gap = abs(step_x * (grid - 1) - step_y * (grid - 1))
                    if best is None or gap < best_gap:
                        best = (left, right, top, bottom, cell_x, cell_y)
                        best_gap = gap
    return best


def _column_edges(pixels, x, height):
    return [_diff(pixels[x - 1, y], pixels[x, y]) >= STRONG for y in range(height)]


def _row_edges(pixels, y, width):
    return [_diff(pixels[x, y - 1], pixels[x, y]) >= STRONG for x in range(width)]


def _pitch(edges):
    """Median gap between strong edges. None when the row has no repeating cells."""
    if len(edges) < 3:
        return None
    gaps = sorted(b - a for a, b in zip(edges, edges[1:]))
    pitch = gaps[len(gaps) // 2]
    if pitch < 2:
        return None
    return pitch


def _edge_positions(pixels, fixed, start, stop, horizontal):
    positions = []
    for index in range(start + 1, stop + 1):
        if horizontal:
            different = _diff(pixels[index - 1, fixed], pixels[index, fixed]) >= STRONG
        else:
            different = _diff(pixels[fixed, index - 1], pixels[fixed, index]) >= STRONG
        if different:
            positions.append(index)
    return _pitch(positions)


def _agrees(pitch, expected):
    if pitch is None:
        return True
    if expected <= 0:
        return False
    return abs(pitch - expected) <= PITCH_TOLERANCE * expected


def _outward_pixels(x0, y0, x1, y1, grid):
    """How far to walk from a seed before stopping at chrome above or below the grid."""
    cell = max((x1 - x0) / (grid - 1), (y1 - y0) / (grid - 1), 1.0)
    return max(int(cell * 5), 28)


def snap_corners(image, top_left, bottom_right, grid, origin=(0, 0), scale_x=1.0, scale_y=1.0):
    """Snap two seeds to the centers of the corner cells.

    `origin` is the screen position of the picture's top-left pixel. `scale_x`
    and `scale_y` are picture pixels per screen pixel. Returns ok False with
    reason "bounds" when the edge runs into the picture boundary, "edge" when
    a seed is outside the grid, "square" when the grid is not square, or
    "grid" when the cell size does not match `grid`.
    """
    if grid < 2 or scale_x <= 0 or scale_y <= 0:
        return _fail("grid")

    rgb = image.convert("RGB")
    pixels = rgb.load()
    width, height = rgb.size
    top_seed = _image_xy(top_left, origin, scale_x, scale_y)
    bottom_seed = _image_xy(bottom_right, origin, scale_x, scale_y)
    if not _inside_photo(top_seed, width, height) or not _inside_photo(bottom_seed, width, height):
        return _fail("bounds")

    y0 = min(top_seed[1], bottom_seed[1])
    y1 = max(top_seed[1], bottom_seed[1])
    x0 = min(top_seed[0], bottom_seed[0])
    x1 = max(top_seed[0], bottom_seed[0])
    if x1 <= x0 or y1 <= y0:
        return _fail("bounds")

    outward = _outward_pixels(x0, y0, x1, y1, grid)
    span_across = width - 1
    left_stop = max(0, top_seed[0] - outward)
    top_stop = max(0, top_seed[1] - outward)
    right_stop = min(width, bottom_seed[0] + 1 + outward)
    bottom_stop = min(height, bottom_seed[1] + 1 + outward)

    lefts = _border_candidates(
        lambda x: _column_edges(pixels, x, height),
        range(top_seed[0], left_stop - 1, -1),
        y0,
        y1,
    )
    tops = _border_candidates(
        lambda y: _row_edges(pixels, y, width),
        range(top_seed[1], top_stop - 1, -1),
        0,
        span_across,
    )
    rights = _border_candidates(
        lambda x: _column_edges(pixels, x, height),
        range(bottom_seed[0] + 1, right_stop),
        y0,
        y1,
    )
    bottoms = _border_candidates(
        lambda y: _row_edges(pixels, y, width),
        range(bottom_seed[1] + 1, bottom_stop),
        0,
        span_across,
    )
    if not lefts or not rights or not tops or not bottoms:
        return _fail("bounds")

    picked = _pick_square_frame(
        pixels,
        lefts,
        rights,
        tops,
        bottoms,
        top_seed,
        bottom_seed,
        grid,
        scale_x,
        scale_y,
    )
    if picked is None:
        return _fail("square")

    left, right, top, bottom, cell_x, cell_y = picked
    step_x = cell_x / scale_x
    step_y = cell_y / scale_y
    scale_mix = (scale_x + scale_y) / 2
    if abs(scale_x - scale_y) > 0.02:
        step = ((right - left) / grid) / scale_mix
        step_x = step_y = step

    return {
        "ok": True,
        "reason": None,
        "top_left": (
            origin[0] + (left + cell_x / 2) / scale_x,
            origin[1] + (top + cell_y / 2) / scale_y,
        ),
        "bottom_right": (
            origin[0] + (right - cell_x / 2) / scale_x,
            origin[1] + (bottom - cell_y / 2) / scale_y,
        ),
        "step_x": step_x,
        "step_y": step_y,
    }


def _image_xy(point, origin, scale_x, scale_y):
    x, y = _xy(point)
    return (
        int(round((x - origin[0]) * scale_x)),
        int(round((y - origin[1]) * scale_y)),
    )


def _inside_photo(point, width, height):
    return 0 <= point[0] < width and 0 <= point[1] < height


def _near_rect(point, left, top, right, bottom, pad_x, pad_y):
    x, y = point
    return (left - pad_x) <= x <= (right + pad_x) and (top - pad_y) <= y <= (bottom + pad_y)
