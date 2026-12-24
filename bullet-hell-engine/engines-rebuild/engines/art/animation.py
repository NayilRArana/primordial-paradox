"""Stage 4, animation: thirteen frames on one row, with their timing.

Input: sprite.json plus sprite.png and sprite_parts.png beside it. Output:
sheet.png (one row of 13 frames, each frame size+16 square) and sheet.json
(frame_w, frame_h, frames, foot, colours, swinging_part, eyes_found, moves).
"""
from __future__ import annotations

import random
from pathlib import Path

import numpy as np
from PIL import Image

from . import common

FRAME_NAMES = [
    "idle_0", "idle_1",
    "bob_0", "bob_1", "bob_2", "bob_3",
    "blink_0", "blink_1",
    "windup_0", "windup_1", "windup_2",
    "hurt_0", "hurt_1",
]
MOVE_NAMES = ["idle", "bob", "blink", "windup", "hurt"]


class AnimationError(Exception):
    pass


def _color_array(image):
    """RGBA PIL image to colour numbers: -1 see through, 0 black, 1..4."""
    arr = np.asarray(image.convert("RGBA"), dtype=np.int16)
    out = np.full(arr.shape[:2], -1, dtype=np.int16)
    opaque = arr[:, :, 3] > 0
    rgb = arr[:, :, :3]
    # map every opaque colour to a small key; the palette has at most 5 colours
    key = (rgb[:, :, 0].astype(np.int32) << 16) | (rgb[:, :, 1].astype(np.int32) << 8) | rgb[:, :, 2]
    return out, key, opaque


def _palette_keys(palette):
    keys = []
    for colour in palette:
        r, g, b = common.hex_rgb(colour)
        keys.append((r << 16) | (g << 8) | b)
    return keys


def _frame_from_array(arr, palette):
    rgba = np.zeros(arr.shape + (4,), dtype=np.uint8)
    for number, colour in enumerate(palette):
        r, g, b = common.hex_rgb(colour)
        rgba[arr == number] = (r, g, b, 255)
    return Image.fromarray(rgba, "RGBA")


def _nearest(value, allowed, palette_rgb):
    best = allowed[0]
    best_d = None
    for option in allowed:
        d = float(np.abs(palette_rgb[value] - palette_rgb[option]).sum())
        if best_d is None or d < best_d - 1e-9:
            best_d = d
            best = option
    return best


def keep_to(arr, palette, sets, offset):
    """Move every opaque pixel to the nearest colour of its tile's set."""
    size = arr.shape[0]
    palette_rgb = np.array([common.hex_rgb(c) for c in palette], dtype=np.float64)
    ox, oy = offset
    ys, xs = np.mgrid[0:size, 0:size]
    ty = (ys + oy) // 8
    tx = (xs + ox) // 8
    ty -= ty.min()
    tx -= tx.min()
    tile = ty * (int(tx.max()) + 1) + tx
    ntiles = int(tile.max()) + 1
    pair_a = tuple(sets[0])
    pair_b = tuple(sets[1])
    costs = {}
    for pair in (pair_a, pair_b):
        allowed = (0,) + pair
        cost = np.zeros((size, size), dtype=np.float64)
        for number in range(5):
            mask = arr == number
            if mask.any():
                cost[mask] = min(float(np.abs(palette_rgb[number] - palette_rgb[a]).sum()) for a in allowed)
        costs[pair] = np.bincount(tile.ravel(), weights=cost.ravel(), minlength=ntiles)
    choose_b = costs[pair_b] < costs[pair_a]
    out = arr.copy()
    for pair, selector in ((pair_a, ~choose_b[tile]), (pair_b, choose_b[tile])):
        allowed = (0,) + pair
        lookup = {number: _nearest(number, allowed, palette_rgb) for number in range(5)}
        pixels = (arr >= 0) & selector
        values = arr[pixels].tolist()
        out[pixels] = [lookup[int(v)] for v in values]
    return out


def _squash(arr, n, cut_row):
    """Drop n rows at the cut row: everything above the cut moves down n."""
    h, w = arr.shape
    cut = max(1, min(h - 1, int(cut_row)))
    out = arr.copy()
    if n > 0:
        n = min(n, cut)
        out[:cut] = -1
        out[n:cut + n] = arr[:cut]
        out[cut:] = arr[cut:]
    elif n < 0:
        n = min(-n, cut)
        out[:cut] = -1
        out[:cut - n] = arr[n:cut]
        out[cut - n:cut] = -1
        out[cut:] = arr[cut:]
    return out


def _lean(arr, far, foot_y, top_y):
    h, w = arr.shape
    out = np.full_like(arr, -1)
    span = max(1, foot_y - top_y)
    for y in range(h):
        dx = int(round(far * (foot_y - y) / float(span)))
        if dx == 0:
            out[y] = arr[y]
        elif dx > 0:
            out[y, dx:] = arr[y, :w - dx]
        else:
            out[y, :w + dx] = arr[y, -dx:]
    return out


def _outline(arr):
    h, w = arr.shape
    opaque = arr >= 0
    padded = np.pad(opaque, 1, constant_values=False)
    beside = ~(padded[0:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, 0:-2] & padded[1:-1, 2:])
    out = arr.copy()
    out[opaque & beside] = 0
    return out


def _raise_part(arr, mask, side):
    h, w = arr.shape
    out = arr.copy()
    out[mask] = -1
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys.tolist(), xs.tolist()):
        ny = y - 4
        nx = x + side
        if 0 <= ny < h and 0 <= nx < w:
            if out[ny, nx] == -1 or (arr[y, x] == 0):
                out[ny, nx] = arr[y, x]
    return _outline(out)


def _draw_eye_line(arr, box, kind, lightest, size):
    x0, y0, x1, y1 = box
    w = x1 - x0
    h = y1 - y0
    cx = (x0 + x1 - 1) / 2.0
    cy = (y0 + y1 - 1) / 2.0
    # shut eye: fill the eye oval with the lightest colour
    for y in range(max(0, y0), min(size, y1)):
        for x in range(max(0, x0), min(size, x1)):
            if ((x - cx) / max(1.0, w / 2.0)) ** 2 + ((y - cy) / max(1.0, h / 2.0)) ** 2 <= 1.15:
                arr[y, x] = lightest
    xa = max(0, x0)
    xb = min(size, x1)
    if kind == "shut":
        row = min(size - 1, max(0, int(round(cy))))
        for x in range(xa, xb):
            arr[row, x] = 0
    else:
        for x in range(xa, xb):
            t = (x - x0) / max(1, w - 1)
            for y in (int(round(y0 + t * (h - 1))), int(round(y1 - 1 - t * (h - 1)))):
                if 0 <= y < size:
                    arr[y, x] = 0


def run(input_path, out_dir, seed=0, size=48):
    input_path = Path(input_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not input_path.exists():
        raise AnimationError("input not found: %s" % input_path)
    sprite_json = common.read_json(input_path)
    base_dir = input_path.parent
    sprite_path = base_dir / "sprite.png"
    parts_path = base_dir / "sprite_parts.png"
    if not sprite_path.exists() or not parts_path.exists():
        raise AnimationError("sprite.png and sprite_parts.png must sit beside %s" % input_path)
    size = int(sprite_json.get("size", size))
    palette = list(sprite_json["colours"])
    frame_side = int(sprite_json.get("frame_side", size + 16))
    foot = sprite_json.get("foot", [size // 2, size])
    cut_row = int(sprite_json.get("cut_row", int(round(0.6 * size))))
    sets = sprite_json.get("sets", [[1, 2], [3, 4]])
    offset = sprite_json.get("tile_offset", [0, 0])
    swing = sprite_json.get("swinging_part", "none")
    swing_side = int(sprite_json.get("swing_side", 1))
    eyes = sprite_json.get("eyes", [])
    eyes_found = bool(sprite_json.get("eyes_found", bool(eyes)))

    sprite_img = Image.open(sprite_path).convert("RGBA")
    sprite_arr, key, opaque = _color_array(sprite_img)
    keys = _palette_keys(palette)
    for number, key_value in enumerate(keys):
        mask = opaque & (key == key_value)
        sprite_arr[mask] = number
    # any colour not in the palette becomes black
    sprite_arr[opaque & (key != keys[0]) & (sprite_arr < 0)] = 0
    sprite_arr[~opaque] = -1
    parts = np.asarray(Image.open(parts_path).convert("L"), dtype=np.uint8)

    lightest = max(range(1, 5), key=lambda i: (common.brightness(common.hex_rgb(palette[i])), -i))

    # bounce: small 1, medium 2, large 3; all fit, seed turns the tie
    bounce_options = [2, 1, 3]
    hop = bounce_options[seed % 3]

    swing_mask = np.zeros((size, size), dtype=bool)
    if isinstance(swing, int) and swing > 0:
        core = parts == swing
        if core.any():
            swing_mask = common.grow(core, 1) & ((parts == 255) | core)

    top_row = int(np.nonzero(np.any(sprite_arr >= 0, axis=1))[0].min()) if (sprite_arr >= 0).any() else 0
    foot_y = int(foot[1])
    foot_x = int(foot[0])

    base = sprite_arr.copy()

    def apply_eyes(arr, kind):
        out = arr.copy()
        for box in eyes:
            _draw_eye_line(out, box, kind, lightest, size)
        return out

    frames = {}
    frames[0] = base.copy()
    frames[1] = _squash(base, 1, cut_row)
    frames[2] = base.copy()
    frames[3] = base.copy()
    frames[4] = base.copy()
    frames[5] = base.copy()
    frames[6] = base.copy()
    frames[7] = apply_eyes(base, "shut")
    leaned = _lean(base, -swing_side, foot_y, top_row)
    frames[8] = leaned
    leaning = _lean(base, -2 * swing_side, foot_y, top_row)
    frames[9] = _raise_part(leaning, swing_mask, swing_side) if swing_mask.any() else leaning
    deep = _lean(base, -3 * swing_side, foot_y, top_row)
    frames[10] = _raise_part(deep, swing_mask, swing_side) if swing_mask.any() else deep
    frames[11] = _lean(_raise_part(base, swing_mask, swing_side) if swing_mask.any() else base,
                      3 * swing_side, foot_y, top_row)
    frames[12] = apply_eyes(_lean(base, 4 * swing_side, foot_y, top_row), "crossed")

    # keep every frame to the sprite's two sets and tile offset
    for index in frames:
        frames[index] = keep_to(frames[index], palette, sets, offset)

    hop_rows = {3: hop, 4: hop + 1, 5: hop, 10: 1}
    sheet = Image.new("RGBA", (frame_side * len(FRAME_NAMES), frame_side), (0, 0, 0, 0))
    for index in range(len(FRAME_NAMES)):
        frame_img = _frame_from_array(frames[index], palette)
        x = 8
        y = 8 - hop_rows.get(index, 0)
        sheet.alpha_composite(frame_img, dest=(index * frame_side + x, y))
    sheet_path = out_dir / "sheet.png"
    common.save_png(sheet, sheet_path)

    # RUNBOOK: wait is 1200 to 2400 ms in steps of 120, seed picks
    wait = 1200 + 120 * random.Random(seed).randrange(11)
    moves = {
        "idle": {"frames": [0, 1], "ms": [480, 480], "loop": True},
        "bob": {"frames": [2, 3, 4, 5], "ms": [140, 140, 140, 140], "loop": True},
        "blink": {"frames": [6, 7], "ms": [wait, 130], "loop": False},
        "windup": {"frames": [8, 9, 10], "ms": [160, 420, 220], "loop": False},
        "hurt": {"frames": [11, 12], "ms": [90, 330], "loop": False},
    }
    report = {
        "stage": "animation",
        "frame_w": int(frame_side),
        "frame_h": int(frame_side),
        "frames": FRAME_NAMES,
        "frame_count": len(FRAME_NAMES),
        "foot": [8 + int(foot[0]), int(frame_side) - 8],
        "sprite_foot": [int(foot[0]), int(foot[1])],
        "colours": palette,
        "sets": [list(s) for s in sets],
        "tile_offset": list(offset),
        "swinging_part": swing,
        "swing_side": swing_side,
        "bounce": int(hop),
        "eyes_found": bool(eyes_found),
        "eyes": eyes,
        "cut_row": int(cut_row),
        "seed": int(seed),
        "wait_ms": int(wait),
        "moves": moves,
        "hop_rows": {str(k): v for k, v in hop_rows.items()},
    }
    sheet_json = out_dir / "sheet.json"
    common.write_json(sheet_json, report)
    choices = [
        {"choice": "swinging_part", "pick": swing if swing != "none" else "none",
         "command": "largest attached part far out to one side; side %d" % swing_side,
         "why": "biggest piece past one fifth of the width from the middle",
         "options": [swing] if swing != "none" else ["none"]},
        {"choice": "bounce", "pick": int(hop),
         "command": "hop %d pixels, all fit under the eight empty rows" % hop,
         "why": "all three hops fit; seed turns the tie", "options": bounce_options},
    ]
    return {
        "inputs": [str(input_path), str(sprite_path), str(parts_path)],
        "outputs": {"sheet.png": str(sheet_path), "sheet.json": str(sheet_json)},
        "choices": choices,
        "warnings": [],
    }
