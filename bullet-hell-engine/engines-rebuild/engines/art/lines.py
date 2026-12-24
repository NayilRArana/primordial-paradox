"""Stage 1, lines: clean a drawing and bridge small breaks.

Input: any PNG drawing Pillow opens: dark lines on light paper, one creature
seen from the front. Output: lines.png (448 by 448, black on white) and
lines.json (size, gap_bridged, line_width, warnings, closed areas and more).
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageOps

from . import common

CANVAS = 448
LONG_SIDE = 440  # the ink box is scaled to fit this, centred on the 448 square
CANDIDATE_GAPS = [0, 8, 16, 24, 32, 48]
MIN_CLOSED_AREA = 24  # RUNBOOK: closed areas count at 24 pixels or more
ALLOWED_MODES = {"1", "L", "LA", "P", "RGB", "RGBA", "CMYK"}


class LinesError(Exception):
    pass


def load_grey(path):
    """Open a drawing and return a float grey array, flattened on white."""
    try:
        original = Image.open(path)
        original.load()
    except Exception as exc:
        raise LinesError("cannot open %s: %s" % (path, exc)) from exc
    image = ImageOps.exif_transpose(original)
    mode = image.mode
    if mode.startswith("I"):
        arr = np.asarray(image).astype(np.float64)
        top = float(arr.max()) if arr.size else 1.0
        arr = np.clip(arr * 255.0 / max(top, 1.0), 0, 255).astype(np.uint8)
        image = Image.fromarray(arr, "L")
    elif mode not in ALLOWED_MODES:
        raise LinesError("picture mode %s is not read; use 1, L, LA, P, RGB, RGBA, CMYK or 16 bit grey" % mode)
    if image.mode in ("RGBA", "LA", "P", "PA"):
        rgba = image.convert("RGBA")
        back = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        back.alpha_composite(rgba)
        image = back
    if image.mode != "L":
        if image.mode == "1":
            image = image.convert("L")
        elif image.mode == "CMYK":
            image = image.convert("RGB").convert("L")
        else:
            image = image.convert("RGB").convert("L")
    return np.asarray(image, dtype=np.float64), original.size


def estimate_paper(grey):
    border = np.concatenate([grey[0, :], grey[-1, :], grey[1:-1, 0], grey[1:-1, -1]])
    return float(np.median(border))


def _simplify_tips(skeleton):
    """Drop redundant skeleton pixels: 2 by 2 blocks and thick tips.

    A pixel with three or more neighbours whose neighbours stay one group
    without it is redundant; removing it turns a lumpy stroke end into a
    single tip. Corners of a plain line are left alone.
    """
    skel = skeleton.copy()
    h, w = skel.shape

    def neighbours_connected(py, px):
        y0, y1 = max(0, py - 1), min(h, py + 2)
        x0, x1 = max(0, px - 1), min(w, px + 2)
        window = skel[y0:y1, x0:x1].copy()
        window[py - y0, px - x0] = False
        points = {(int(yy) + y0, int(xx) + x0)
                  for yy, xx in zip(*np.nonzero(window))}
        if not points:
            return True
        seed = next(iter(points))
        seen = {seed}
        stack = [seed]
        while stack:
            cy, cx = stack.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (cy + dy, cx + dx)
                    if q in points and q not in seen:
                        seen.add(q)
                        stack.append(q)
        return len(seen) == len(points)

    for _outer in range(12):
        changed = False
        # 2 by 2 blocks
        for _round in range(80):
            blocks = skel[:-1, :-1] & skel[:-1, 1:] & skel[1:, :-1] & skel[1:, 1:]
            ys, xs = np.nonzero(blocks)
            if len(ys) == 0:
                break
            removed = False
            for y, x in zip(ys.tolist(), xs.tolist()):
                for py, px in ((y + 1, x + 1), (y + 1, x), (y, x + 1), (y, x)):
                    if skel[py, px] and neighbours_connected(py, px):
                        skel[py, px] = False
                        removed = True
                        changed = True
                        break
                if removed:
                    break
            if not removed:
                break
        # thick tips and little loops
        degree = common.neighbour_count(skel)
        for _round in range(400):
            ys, xs = np.nonzero(skel & (degree >= 3))
            removed = False
            for y, x in zip(ys.tolist(), xs.tolist()):
                if not skel[y, x] or degree[y, x] < 3:
                    continue
                if neighbours_connected(int(y), int(x)):
                    skel[y, x] = False
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if (dy or dx) and 0 <= y + dy < h and 0 <= x + dx < w:
                                degree[y + dy, x + dx] -= 1
                    removed = True
                    changed = True
                    break
            if not removed:
                break
        if not changed:
            break
    return skel


def _prune_spurs(skeleton, limit=4):
    """Remove short branches at junctions (the corners left by a cut stroke)."""
    skel = _simplify_tips(skeleton)
    h, w = skel.shape
    for _round in range(3):
        changed = False
        degree = common.neighbour_count(skel)
        ys, xs = np.nonzero(skel & (degree == 1))
        for y, x in zip(ys.tolist(), xs.tolist()):
            path = [(y, x)]
            back = None
            cy, cx = y, x
            hit_junction = False
            for _step in range(limit):
                steps = []
                for dy, dx in common._NEIGHBOURS:
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and skel[ny, nx] and (ny, nx) != back:
                        steps.append((ny, nx))
                if len(steps) != 1:
                    break
                back = (cy, cx)
                cy, cx = steps[0]
                path.append((cy, cx))
                if degree[cy, cx] >= 3:
                    hit_junction = True
                    break
            if hit_junction and len(path) - 1 <= limit:
                for py, px in path[:-1]:
                    if skel[py, px]:
                        skel[py, px] = False
                        changed = True
        if not changed:
            break
    return _simplify_tips(skel)


def _find_ends(skeleton):
    """Loose ends of a skeleton: (y, x, heading y, heading x, walked)."""
    h, w = skeleton.shape
    degree = common.neighbour_count(skeleton)
    end_ys, end_xs = np.nonzero(skeleton & (degree == 1))
    ends = []
    for y, x in zip(end_ys.tolist(), end_xs.tolist()):
        back = None
        cy, cx = y, x
        walked = 0
        while walked < 18:
            steps = []
            for dy, dx in common._NEIGHBOURS:
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and skeleton[ny, nx] and (ny, nx) != back:
                    steps.append((ny, nx))
            if len(steps) != 1:
                break
            back = (cy, cx)
            cy, cx = steps[0]
            walked += 1
            if degree[cy, cx] >= 3:
                break
        if walked < 6:
            continue
        hy, hx = y - cy, x - cx
        norm = math.hypot(hy, hx)
        if norm <= 0:
            continue
        ends.append({
            "y": y, "x": x, "hy": hy / norm, "hx": hx / norm,
            "walked": walked, "long": walked >= 18,
        })
    return ends


def bridge_breaks(ink, width, gap, ends=None):
    """Bridge line ends up to the given gap. Returns a new ink mask."""
    if gap <= 0:
        return ink.copy()
    h, w = ink.shape
    if ends is None:
        ends = _find_ends(_prune_spurs(common.thin(ink)))
    if not ends:
        return ink.copy()

    added = np.zeros_like(ink)
    used = set()
    pairs = []
    for i in range(len(ends)):
        a = ends[i]
        for j in range(i + 1, len(ends)):
            b = ends[j]
            dy = b["y"] - a["y"]
            dx = b["x"] - a["x"]
            dist = math.hypot(dy, dx)
            if dist <= 0 or dist > gap + width:
                continue
            uy, ux = dy / dist, dx / dist
            cos_a = a["hy"] * uy + a["hx"] * ux
            cos_b = b["hy"] * (-uy) + b["hx"] * (-ux)
            if cos_a > 0.7 and cos_b > 0.7:
                pairs.append((dist, i, j))
    pairs.sort()
    line_width = max(2.0, 0.8 * width)
    for dist, i, j in pairs:
        if i in used or j in used:
            continue
        used.add(i)
        used.add(j)
        mask = common.draw_line_mask((h, w), (ends[i]["x"], ends[i]["y"]),
                                     (ends[j]["x"], ends[j]["y"]), line_width)
        added |= mask

    # A long end with no partner casts rays for a line that stops short of
    # another line. A ray that lands in the stroke's own thickness is ignored.
    # the core of a stroke: rays that stay inside this are the same line
    k = max(1, int(round(width * 0.25)))
    own = common.grow(common.shrink(ink, k), k + 2)
    reach = gap // 2  # RUNBOOK: rays reach up to half the gap plus line width
    # a ray starts by passing its own end's ragged nubs, so a hit nearer
    # than this is the same stroke, not the far side of a break
    d_min = max(3, int(round(0.75 * width)))
    for index, end in enumerate(ends):
        if index in used or not end["long"]:
            continue
        best = None
        base_angle = math.atan2(end["hy"], end["hx"])
        # A fan of rays: a break cut across a corner needs a wide fan, so a
        # ray may look almost sideways along the curve.
        for angle in range(-80, 81, 5):
            rad = base_angle + math.radians(angle)
            hy, hx = math.sin(rad), math.cos(rad)
            limit = reach + width
            steps = int(math.ceil(limit))
            for step in range(2, steps + 1):
                ny = int(round(end["y"] + hy * step))
                nx = int(round(end["x"] + hx * step))
                if not (0 <= ny < h and 0 <= nx < w):
                    break
                if ink[ny, nx] and not own[ny, nx]:
                    if step < d_min:
                        # a nub of the same stroke's end: look further out
                        continue
                    score = step + abs(angle) / 15.0
                    if best is None or score < best[0]:
                        best = (score, nx, ny)
                    break
        if best is not None:
            mask = common.draw_line_mask((h, w), (end["x"], end["y"]), (best[1], best[2]), line_width)
            added |= mask
            used.add(index)
    return ink | added


def measure(ink, width):
    """Closed areas and enclosed area for an ink mask."""
    h, w = ink.shape
    labels, count = common.label(~ink)
    closed = 0
    enclosed = 0
    if count:
        areas = np.bincount(labels.ravel(), minlength=count + 1)
        border = set(np.unique(np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]])).tolist())
        for number in range(1, count + 1):
            if number in border:
                continue
            area = int(areas[number])
            enclosed += area
            if area >= MIN_CLOSED_AREA:
                closed += 1
    # loose long ends left on the final skeleton
    skeleton = _prune_spurs(common.thin(ink))
    degree = common.neighbour_count(skeleton)
    loose = 0
    end_ys, end_xs = np.nonzero(skeleton & (degree == 1))
    for y, x in zip(end_ys.tolist(), end_xs.tolist()):
        back = None
        cy, cx = y, x
        walked = 0
        while walked < 18:
            steps = []
            for dy, dx in common._NEIGHBOURS:
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and skeleton[ny, nx] and (ny, nx) != back:
                    steps.append((ny, nx))
            if len(steps) != 1:
                break
            back = (cy, cx)
            cy, cx = steps[0]
            walked += 1
            if degree[cy, cx] >= 3:
                break
        if walked >= 18:
            loose += 1
    return closed, enclosed, loose


def run(input_path, out_dir, seed=0, size=48):
    out_dir = common.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    grey, original_size = load_grey(input_path)
    paper = estimate_paper(grey)
    inverted = False
    if paper < 128:
        grey = 255.0 - grey
        inverted = True
        paper = estimate_paper(grey)
    if paper < 1:
        paper = 255.0
    grey = np.minimum(255.0, grey * 255.0 / paper)
    threshold = common.otsu(np.clip(grey, 0, 255).astype(np.uint8), 88, 215)
    ink = grey < threshold
    if ink.sum() < 16:
        raise LinesError("no lines found")

    labels, count = common.label(ink)
    specks = 0
    if count:
        areas = np.bincount(labels.ravel(), minlength=count + 1)
        for number in range(1, count + 1):
            if areas[number] < 8:
                ink[labels == number] = False
                specks += 1
    if ink.sum() < 16:
        raise LinesError("no lines found")

    box = common.area_box(ink)
    x0, y0, x1, y1 = box
    crop = ink[y0:y1, x0:x1]
    bh, bw = crop.shape
    scale = LONG_SIDE / float(max(bw, bh))
    new_w = max(1, int(round(bw * scale)))
    new_h = max(1, int(round(bh * scale)))
    crop_img = Image.fromarray((crop.astype(np.uint8) * 255), "L")
    crop_img = crop_img.resize((new_w, new_h), Image.LANCZOS)
    canvas = Image.new("L", (CANVAS, CANVAS), 0)
    ox = (CANVAS - new_w) // 2
    oy = (CANVAS - new_h) // 2
    canvas.paste(crop_img, (ox, oy))
    ink = np.asarray(canvas, dtype=np.uint8) > 128

    skeleton = common.thin(ink)
    width = float(ink.sum()) / max(1.0, float(skeleton.sum()))
    width = float(min(max(width, 2.0), 16.0))

    measurements = {}
    best_area = 0
    ends = _find_ends(_prune_spurs(common.thin(ink)))
    stats_cache = {}
    for gap in CANDIDATE_GAPS:
        bridged = bridge_breaks(ink, width, gap, ends=ends)
        key = bridged.tobytes()
        if key in stats_cache:
            stats = stats_cache[key]
        else:
            stats = measure(bridged, width)
            stats_cache[key] = stats
        closed, enclosed, loose = stats
        total = int(bridged.sum()) + enclosed
        measurements[gap] = {
            "bridged": bridged, "closed": closed, "enclosed": enclosed,
            "loose": loose, "area": total,
        }
        best_area = max(best_area, total)

    whole = [gap for gap in CANDIDATE_GAPS
             if measurements[gap]["area"] >= 0.97 * max(1, best_area)]
    max_closed = max(measurements[gap]["closed"] for gap in whole) if whole else 0
    candidates = [gap for gap in whole if measurements[gap]["closed"] == max_closed]
    if not candidates:
        candidates = [0]
    # The seed changes nothing in lines: keep the smallest gap that works.
    chosen = candidates[0]
    final = measurements[chosen]["bridged"]
    warnings = []
    closed = measurements[chosen]["closed"]
    if closed == 0:
        warnings.append("no closed areas")
    if measurements[chosen]["loose"] > 0:
        warnings.append("%d loose ends left" % measurements[chosen]["loose"])
    if measurements[chosen]["area"] < 2 * int(final.sum()):
        warnings.append("the closed area is under twice the ink")

    lines_png = out_dir / "lines.png"
    image = Image.fromarray(np.where(final, 0, 255).astype(np.uint8), "L")
    common.save_png(image, lines_png)

    report = {
        "stage": "lines",
        "size": CANVAS,
        "source_size": [int(original_size[0]), int(original_size[1])],
        "gap_bridged": int(chosen),
        "line_width": round(width, 2),
        "warnings": warnings,
        "closed_areas": int(closed),
        "specks_removed": int(specks),
        "ends_left": int(measurements[chosen]["loose"]),
        "ink_pixels": int(final.sum()),
        "inverted": bool(inverted),
        "threshold": int(threshold),
        "thresholds": {"low": 88, "high": 215, "value": int(threshold)},
        "candidates": {
            str(gap): {
                "closed": int(measurements[gap]["closed"]),
                "area": int(measurements[gap]["area"]),
                "loose": int(measurements[gap]["loose"]),
                "whole": bool(gap in whole),
            } for gap in CANDIDATE_GAPS
        },
    }
    lines_json = out_dir / "lines.json"
    common.write_json(lines_json, report)
    choices = [{
        "choice": "gap",
        "pick": int(chosen),
        "command": "bridged breaks up to %d pixels; %d closed areas" % (chosen, closed),
        "why": "smallest whole drawing, then the most closed areas"
               if len(candidates) > 1 else "only whole gap with the most closed areas",
        "options": [int(g) for g in candidates],
    }]
    return {
        "inputs": [str(input_path)],
        "outputs": {"lines.png": str(lines_png), "lines.json": str(lines_json)},
        "choices": choices,
        "warnings": warnings,
    }
