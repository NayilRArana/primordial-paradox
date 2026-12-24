"""Shared helpers for the tier 0 art engine.

Plain words. No model, no network. numpy and Pillow only.
Pictures are kept as colour numbers in some places: -1 is see through,
0 is black, 1 to 4 are the scheme colours.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

BLACK = "000000"

# The 64 colours of the NES 2C02 palette, used for the dark lines, the eight
# schemes and the night sky. Typed in from the console palette table.
NES_PALETTE = [
    "7c7c7c", "0000fc", "0000bc", "4428bc", "940084", "a80020", "a81000", "881400",
    "503000", "007800", "006800", "005800", "004058", "000000", "000000", "000000",
    "bcbcbc", "0078f8", "0058f8", "6844fc", "d800cc", "e40058", "f83800", "e45c10",
    "ac7c00", "00b800", "00a800", "00a844", "008888", "000000", "000000", "000000",
    "f8f8f8", "3cbcfc", "6888fc", "9878f8", "f878f8", "f85898", "f87858", "fca044",
    "f8b800", "b8f818", "58d854", "58f898", "00e8d8", "787878", "000000", "000000",
    "fcfcfc", "a4e4fc", "b8b8f8", "d8b8f8", "f8b8f8", "f8a4c0", "f0d0b0", "fce0a8",
    "f8d878", "d8f878", "b8f8b8", "b8f8d8", "00fcfc", "f8d8f8", "000000", "000000",
]

# Eight fixed schemes of four NES colours. Black is always the line colour and
# is added in front of each scheme when it is painted.
SCHEMES = [
    ("holly", ["fcfcfc", "f8b800", "f83800", "f87858"]),
    ("tin", ["bcbcbc", "f83800", "0058f8", "f8b8f8"]),
    ("frost", ["a4e4fc", "0058f8", "fcfcfc", "f878f8"]),
    ("berry", ["d8b8f8", "ac7c00", "f8a4c0", "fcfcfc"]),
    ("cocoa", ["fce0a8", "ac7c00", "f87858", "fcfcfc"]),
    ("mint", ["b8f8d8", "008888", "f85898", "f8d878"]),
    ("ember", ["f8b860", "a81000", "fce0a8", "6844fc"]),
    ("plum", ["f8a4c0", "4428bc", "58d854", "fcfcfc"]),
]

SKY_CHOICES = [
    ("navy", "084058"),
    ("indigo", "0808bc"),
    ("violet", "4428bc"),
    ("black", "000000"),
]


def hex_rgb(value):
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def rgb_hex(rgb):
    return "%02x%02x%02x" % (int(rgb[0]), int(rgb[1]), int(rgb[2]))


def brightness(rgb):
    return 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]


def rgb_distance(a, b):
    return float(np.abs(np.asarray(a, float) - np.asarray(b, float)).sum())


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")


def save_png(image, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=False)


def composite_rgba(image, colour=(255, 255, 255)):
    """Flatten an RGBA picture on a solid colour and return RGB."""
    if image.mode != "RGBA":
        return image.convert("RGB")
    bg = Image.new("RGBA", image.size, colour + (255,))
    bg.alpha_composite(image)
    return bg.convert("RGB")


def to_rgba_image(colour_numbers, palette):
    """Turn an array of colour numbers (-1 see through, 0 black, 1..4 scheme)."""
    arr = np.asarray(colour_numbers, dtype=np.int16)
    h, w = arr.shape
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for number, colour in enumerate(palette):
        mask = arr == number
        if not mask.any():
            continue
        r, g, b = hex_rgb(colour)
        rgba[mask] = (r, g, b, 255)
    return Image.fromarray(rgba, "RGBA")


def otsu(values, low=88, high=215):
    """Otsu threshold of a uint8 grey array, clipped to the given range."""
    arr = np.asarray(values, dtype=np.uint8)
    hist = np.bincount(arr.ravel(), minlength=256).astype(np.float64)
    total = hist.sum()
    if total <= 0:
        return int((low + high) // 2)
    sum_all = float(np.dot(np.arange(256), hist))
    weight_b = 0.0
    sum_b = 0.0
    best_t = 128
    best_var = -1.0
    for t in range(256):
        weight_b += hist[t]
        if weight_b <= 0:
            continue
        weight_f = total - weight_b
        if weight_f <= 0:
            break
        sum_b += t * hist[t]
        mean_b = sum_b / weight_b
        mean_f = (sum_all - sum_b) / weight_f
        var = weight_b * weight_f * (mean_b - mean_f) ** 2
        if var > best_var:
            best_var = var
            best_t = t
    return int(min(max(best_t, low), high))


def label(mask):
    """Label side joined pieces in reading order (runs of each row, union find).

    Returns (labels, count). Labels are 1..count, 0 is False.
    """
    mask = np.asarray(mask, dtype=bool)
    h, w = mask.shape
    labels = np.zeros((h, w), dtype=np.int32)
    parent = [0]

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    previous = []
    for y in range(h):
        row = mask[y]
        if not row.any():
            previous = []
            continue
        padded = np.concatenate(([False], row, [False]))
        diff = np.diff(padded.astype(np.int8))
        starts = np.flatnonzero(diff == 1)
        ends = np.flatnonzero(diff == -1)
        runs = []
        for start, end in zip(starts.tolist(), ends.tolist()):
            number = len(parent)
            parent.append(number)
            labels[y, start:end] = number
            for ps, pe, pn in previous:
                if ps < end and start < pe:
                    union(number, pn)
            runs.append((start, end, number))
        previous = runs

    roots = {}
    next_number = 0
    for y in range(h):
        row = labels[y]
        for number in np.unique(row):
            if number == 0:
                continue
            root = find(int(number))
            if root not in roots:
                next_number += 1
                roots[root] = next_number
            row[row == number] = roots[root]
    return labels, next_number


def grow(mask, radius):
    """True where any pixel within a square of the given radius is true."""
    mask = np.asarray(mask, dtype=bool)
    if radius <= 0:
        return mask.copy()
    h, w = mask.shape
    total = np.zeros((h + 1, w + 1), dtype=np.int64)
    total[1:, 1:] = mask.astype(np.int64).cumsum(0).cumsum(1)
    ys = np.arange(h)
    xs = np.arange(w)
    y0 = np.clip(ys - radius, 0, h)
    y1 = np.clip(ys + radius + 1, 0, h)
    x0 = np.clip(xs - radius, 0, w)
    x1 = np.clip(xs + radius + 1, 0, w)
    summed = (
        total[y1[:, None], x1[None, :]]
        - total[y0[:, None], x1[None, :]]
        - total[y1[:, None], x0[None, :]]
        + total[y0[:, None], x0[None, :]]
    )
    return summed > 0


def shrink(mask, radius):
    """True where every pixel within a square of the given radius is true."""
    mask = np.asarray(mask, dtype=bool)
    if radius <= 0:
        return mask.copy()
    return ~grow(~mask, radius)


_NEIGHBOURS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def thin(mask):
    """Zhang and Suen thinning to one pixel. Returns a bool array."""
    img = np.asarray(mask, dtype=np.uint8).copy()
    if not img.any():
        return img.astype(bool)
    while True:
        changed = False
        for step in (0, 1):
            padded = np.pad(img, 1)
            p2 = padded[0:-2, 1:-1]
            p3 = padded[0:-2, 2:]
            p4 = padded[1:-1, 2:]
            p5 = padded[2:, 2:]
            p6 = padded[2:, 1:-1]
            p7 = padded[2:, 0:-2]
            p8 = padded[1:-1, 0:-2]
            p9 = padded[0:-2, 0:-2]
            neighbours = (p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9).astype(np.int16)
            transitions = (
                ((p2 == 0) & (p3 == 1)).astype(np.int16)
                + ((p3 == 0) & (p4 == 1))
                + ((p4 == 0) & (p5 == 1))
                + ((p5 == 0) & (p6 == 1))
                + ((p6 == 0) & (p7 == 1))
                + ((p7 == 0) & (p8 == 1))
                + ((p8 == 0) & (p9 == 1))
                + ((p9 == 0) & (p2 == 1))
            )
            if step == 0:
                extra = ((p2 * p4 * p6) == 0) & ((p4 * p6 * p8) == 0)
            else:
                extra = ((p2 * p4 * p8) == 0) & ((p2 * p6 * p8) == 0)
            remove = (img == 1) & (neighbours >= 2) & (neighbours <= 6) & (transitions == 1) & extra
            if remove.any():
                img[remove] = 0
                changed = True
        if not changed:
            break
    return img.astype(bool)


def neighbour_count(mask):
    mask = np.asarray(mask, dtype=np.uint8)
    h, w = mask.shape
    padded = np.pad(mask, 1)
    total = np.zeros((h, w), dtype=np.int16)
    for dy, dx in _NEIGHBOURS:
        total += padded[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
    return total


def draw_line_mask(shape, p0, p1, width):
    """Bool mask of a round ended line from p0 to p1 (x, y in pixels)."""
    h, w = shape
    canvas = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(canvas)
    draw.line([(float(p0[0]), float(p0[1])), (float(p1[0]), float(p1[1]))], fill=255,
              width=max(1, int(round(width))))
    radius = max(0, int(width) // 2)
    if radius > 0:
        for x, y in (p0, p1):
            draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=255)
    return np.asarray(canvas, dtype=np.uint8) > 0


def _default_font():
    try:
        return ImageFont.load_default()
    except Exception:
        return None


def sheet(pictures, names, scale, paper="7c7c7c"):
    """An RGB board of pictures resized NEAREST by scale, side by side.

    Eight pixels from the left and top, eight apart. Board height is the
    tallest picture plus 24. Each name is printed in black at (x, its height
    + 10).
    """
    scaled = []
    for picture in pictures:
        scaled.append(picture.resize((picture.width * scale, picture.height * scale), Image.NEAREST))
    pad = 8
    width = pad + sum(s.width + pad for s in scaled)
    tallest = max((s.height for s in scaled), default=0)
    height = tallest + 24
    board = Image.new("RGB", (width, height), "#" + paper.lstrip("#"))
    draw = ImageDraw.Draw(board)
    font = _default_font()
    x = pad
    for picture, name in zip(scaled, names):
        rgb = composite_rgba(picture, hex_rgb(paper))
        board.paste(rgb, (x, pad))
        name_y = picture.height + 10
        if font is not None:
            draw.text((x, name_y), str(name), fill=(0, 0, 0), font=font)
        else:
            draw.rectangle([x, name_y, x + 4 * len(str(name)), name_y + 8],
                           fill=(0, 0, 0))
        x += picture.width + pad
    return board


def draw_text(image, xy, text, fill=(0, 0, 0)):
    draw = ImageDraw.Draw(image)
    font = _default_font()
    if font is not None:
        draw.text((int(xy[0]), int(xy[1])), str(text), fill=fill, font=font)
    else:
        draw.rectangle([xy[0], xy[1], xy[0] + 4 * len(str(text)), xy[1] + 8], fill=fill)


def area_box(mask):
    """Bounding box (x0, y0, x1, y1) with x1, y1 exclusive, or None."""
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return None
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def parse_size(value):
    if isinstance(value, bool) or (isinstance(value, float) and not value.is_integer()):
        raise ValueError("size must be 16 to 128 in steps of 8")
    if isinstance(value, str) and not value.strip().lstrip("+-").isdigit():
        raise ValueError("size must be 16 to 128 in steps of 8")
    value = int(value)
    if value < 16 or value > 128 or (value - 16) % 8 != 0:
        raise ValueError("size must be 16 to 128 in steps of 8")
    return value
