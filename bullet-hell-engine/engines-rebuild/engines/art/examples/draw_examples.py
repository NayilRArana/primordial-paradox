"""Draw the three example drawings: ghost.png, knight.png, ghost_rough.png.

Run from the project folder:
    python -m engines.art.examples.draw_examples --out engines/art/examples

They are drawn at twice 512 and shrunk with Lanczos: white fills first, black
outlines after, later shapes cover earlier ones. The rough ghost has a shaky
outline, five breaks, five white dots, uneven light and grey specks.
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SIZE = 512
SCALE = 2
INK = 10


class Canvas:
    """Draw at twice size in 512 coordinates, then shrink to 512."""

    def __init__(self):
        self.side = SIZE * SCALE
        self.image = Image.new("L", (self.side, self.side), 255)
        self.draw = ImageDraw.Draw(self.image)

    def _p(self, x, y):
        return (int(round(x * SCALE)), int(round(y * SCALE)))

    def ellipse(self, cx, cy, rx, ry, fill=False, width=INK):
        box = [self._p(cx - rx, cy - ry), self._p(cx + rx, cy + ry)]
        if fill:
            self.draw.ellipse(box, fill=0)
        else:
            self.draw.ellipse(box, outline=0, width=width * SCALE)

    def arc(self, cx, cy, rx, ry, start, end, width=INK):
        box = [self._p(cx - rx, cy - ry), self._p(cx + rx, cy + ry)]
        self.draw.arc(box, start=start, end=end, fill=0, width=width * SCALE)

    def line(self, points, width=INK, closed=False):
        pts = [self._p(x, y) for x, y in points]
        if closed:
            pts.append(pts[0])
        self.draw.line(pts, fill=0, width=width * SCALE, joint="curve")
        r = (width * SCALE) // 2
        for px, py in pts:
            self.draw.ellipse([px - r, py - r, px + r, py + r], fill=0)

    def erase_ellipse(self, cx, cy, rx, ry):
        box = [self._p(cx - rx, cy - ry), self._p(cx + rx, cy + ry)]
        self.draw.ellipse(box, fill=255)

    def result(self):
        return self.image.resize((SIZE, SIZE), Image.LANCZOS)


def ghost_points():
    """Closed outline of the ghost: round top, straight sides, four hem bumps."""
    points = []
    for angle in range(180, 361, 4):
        rad = math.radians(angle)
        points.append((256 + 142 * math.cos(rad), 236 + 144 * math.sin(rad)))
    points.append((398, 320))
    points.append((398, 408))
    # hem: four downward bumps from right to left at y 408
    left = 398
    for _ in range(4):
        width = 70.5
        for step in range(0, 21):
            t = step / 20.0
            x = left - width * t
            y = 408 + 26 * math.sin(math.pi * t)
            points.append((x, y))
        left -= width
    points.append((116, 320))
    return points


def draw_ghost(canvas, wobble=None):
    rng = random.Random(7)

    def nudge(points):
        if wobble is None:
            return points
        out = []
        for index, (x, y) in enumerate(points):
            j = (rng.random() - 0.5) * 2 * wobble * 1.1 if index % 6 == 0 else 0.0
            k = (rng.random() - 0.5) * 2 * wobble * 1.1 if index % 6 == 0 else 0.0
            out.append((x + j, y + k))
        return out

    body = nudge(ghost_points())
    # white fill under the outline so shapes cover earlier ones
    canvas.draw.polygon([canvas._p(x, y) for x, y in body], fill=255)
    canvas.line(body, closed=True)
    # mittens (arms sticking out both sides)
    canvas.erase_ellipse(80, 306, 36, 28)
    canvas.erase_ellipse(432, 306, 36, 28)
    canvas.ellipse(80, 306, 36, 28)
    canvas.ellipse(432, 306, 36, 28)
    # eyes: solid black ovals, level, a pair, with a white glint each
    for cx in (211, 301):
        canvas.ellipse(cx, 224, 14, 20, fill=True)
        canvas.draw.ellipse([canvas._p(cx - 9, 213), canvas._p(cx - 1, 221)], fill=255)
    # smile: an open arc in the lower face
    canvas.arc(256, 268, 40, 30, 20, 160)


def draw_knight(canvas):
    # plume
    canvas.ellipse(256, 52, 28, 20, fill=True)
    canvas.ellipse(256, 52, 28, 20)
    # helmet
    helmet = [(168, 196), (168, 112), (196, 78), (316, 78), (344, 112), (344, 196)]
    canvas.draw.polygon([canvas._p(x, y) for x, y in helmet], fill=255)
    canvas.line(helmet, closed=True)
    # eyes
    for cx in (218, 294):
        canvas.ellipse(cx, 148, 12, 18, fill=True)
        canvas.draw.ellipse([canvas._p(cx - 5, 131), canvas._p(cx + 3, 139)], fill=255)
    # visor line
    canvas.line([(190, 174), (322, 174)], width=6)
    # body
    body = [(180, 196), (332, 196), (356, 420), (156, 420)]
    canvas.draw.polygon([canvas._p(x, y) for x, y in body], fill=255)
    canvas.line(body, closed=True)
    # belt
    canvas.line([(166, 348), (346, 348)], width=6)
    # boots
    for x0, x1 in ((164, 240), (272, 348)):
        boots = [(x0, 420), (x1, 420), (x1, 474), (x0, 474)]
        canvas.draw.polygon([canvas._p(x, y) for x, y in boots], fill=255)
        canvas.line(boots, closed=True)
    # sword arm: blade, guard and fist sticking out to the right
    blade = [(402, 118), (426, 118), (426, 372), (402, 372)]
    canvas.draw.polygon([canvas._p(x, y) for x, y in blade], fill=255)
    canvas.line(blade, closed=True)
    guard = [(378, 372), (450, 372), (450, 390), (378, 390)]
    canvas.draw.polygon([canvas._p(x, y) for x, y in guard], fill=255)
    canvas.line(guard, closed=True)
    canvas.erase_ellipse(414, 412, 26, 22)
    canvas.ellipse(414, 412, 26, 22)
    # arm joining body to fist
    canvas.line([(350, 300), (414, 390)], width=INK)


def make_ghost():
    canvas = Canvas()
    draw_ghost(canvas)
    return canvas.result()


def make_knight():
    canvas = Canvas()
    draw_knight(canvas)
    return canvas.result()


def make_ghost_rough():
    canvas = Canvas()
    draw_ghost(canvas, wobble=2.0)
    rough = canvas.result()
    draw = ImageDraw.Draw(rough)
    # five breaks in the outline
    breaks = [(150, 140), (404, 330), (256, 448), (62, 300), (405, 270)]
    for cx, cy in breaks:
        draw.rectangle([cx - 5, cy - 1, cx + 5, cy + 16], fill=255)
    # five white dots on ink lines
    for cx, cy in ((134, 190), (115, 248), (397, 240), (218, 345), (58, 292)):
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=255)
    arr = np.asarray(rough, dtype=np.float64)
    # uneven light: darken toward 62 percent along a diagonal gradient
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    ramp = np.clip((xx * 0.7 + yy * 0.7) / (SIZE * 1.4), 0.0, 1.0)
    arr = np.clip(arr * (1.0 - 0.38 * ramp), 0, 255)
    # 256 grey 98 specks, 2 by 2
    rng = random.Random(7)
    for _ in range(256):
        x = rng.randrange(0, SIZE - 2)
        y = rng.randrange(0, SIZE - 2)
        arr[y:y + 2, x:x + 2] = 98
    return Image.fromarray(arr.astype(np.uint8), "L")


def draw_all(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, maker in (("ghost.png", make_ghost), ("knight.png", make_knight),
                        ("ghost_rough.png", make_ghost_rough)):
        image = maker()
        path = out / name
        image.save(path, format="PNG")
        paths[name] = str(path)
    return paths


def run(source=None, out=None, seed=0, ladder=0):
    """Stage-style wrapper: draw the examples into out and return their paths.

    source and ladder are accepted for callers built around the book's
    examples/draw_examples.run(source, out, seed, ladder); the drawings are
    fixed, so seed, source and ladder change nothing.
    """
    return draw_all(out if out is not None else source)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw the three example drawings.")
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent))
    args = parser.parse_args(argv)
    for name, path in draw_all(args.out).items():
        print(name, path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
