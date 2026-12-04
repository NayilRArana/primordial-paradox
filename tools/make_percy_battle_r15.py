#!/usr/bin/env python3
"""R15 Percy battle sheet (art lane 3): model drawn art, converted.

The sheet is genuinely new art drawn by the image model (edit jobs
r15-art2-percy-strip-a/c in knowledge/round2-2026-12-02/ART-JOBS.json,
judged ACCEPT in ART-RESULTS.jsonl), not a recolour of the old sheet.
This script converts the accepted strip to the fixed battle sheet format:
168x32, seven frames of 24x32, colours snapped to PERCY_BOSS_PALETTE
(tools/make_r3_art.py), every frame inside its 24x32 slot with a 1 px
side margin (the R14 box fit rule), feet on a shared baseline.

Art lane 3 fixes the conversion, not the concept. The art lane 2 wired
sheet (hash 8f1e6d05...) was REJECTED twice by Meta on weapon legibility
at 24x32 and beard detail. The strip itself shows both weapons and a
full beard clearly (strip level ACCEPT), so the loss is in the shrink:
a 1 px steel shaft averages against the black matte and snaps dark,
a black pistol on a black judge canvas is invisible, and the beard
averages into the hair colour. Two recorded emphasis steps fix that,
both palette legal and both printed by the script:

  5. Frame level hand touch up (lane 3, printed per frame): steel
     dilated 1 px into transparent neighbours (thicker prongs);
     black components touching steel (the flintlock barrel beside
     its steel lock) get a 1 px steel outline into transparent
     pixels, so the black pistol reads on the black judge canvas;
     shaft completion fills the prong centre column into
     transparent pixels below the prongs, so a shaft that averaged
     away in the shrink reads as a line again; ginger touching
     skin (the beard) grows 1 px downward into transparent or navy
     pixels, so every face carries a distinct beard mass below the
     chin. Dilation never leaves the 1 px side margin and never
     changes a figure pixel outside those rules. A final local per
     tile solver pass restores NES tile legality.

Conversion steps 1 to 4, all deterministic:
  1. Black background matte with hole fill (figure_mask), so the
     background becomes transparent and enclosed details survive.
     Dark navy stays inside the figure because background like means
     true black: every channel low and nearly equal.
  2. The strip is cut into 7 pose bands of equal width, each boundary
     snapped to the emptiest column nearby.
  3. Each pose is scaled to fill the slot height (capped by the
     22 px inner width), feet on the shared baseline, so no pose
     shrinks into a small figure inside its 24x32 slot. The tallest
     poses fill the 32 px height; kneeling and stride poses fill
     as much of it as their own proportions allow.
  4. Staged downscale: BOX average to 3x target, snap to the palette,
     NEAREST to final size, so edges stay hard at 8-bit size.
  5 and 6. Emphasis as above. Local per tile colour solver
     (make_r3_art._enforce_local) plus the dominant colour restore
     run before step 6, then nes_check gates the write: the script
     refuses to write a sheet that fails nes_check.

Run: .venv/Scripts/python.exe tools/make_percy_battle_r15.py
"""
import os
import sys
from collections import Counter, deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from PIL import Image

# Accepted candidate strip, judged ACCEPT in ART-RESULTS.jsonl.
STRIP = os.path.join(ROOT, "knowledge", "round2-2026-12-02", "art",
                     "r15_art2_percy_strip_c.png")
DST = os.path.join(ROOT, "game", "sprites_src", "chars", "percy_battle.png")


def figure_mask(strip):
    """Matte for art on a black background: a pixel is background like
    when every channel is low and the channels are nearly equal (true
    black), which keeps dark navy (blue channel well above the rest)
    inside the figure. Background touching the border is transparent,
    enclosed black details become figure again (hole fill)."""
    width, height = strip.size
    px = strip.convert("RGB").load()

    def background_like(x, y):
        r, g, b = px[x, y]
        hi = max(r, g, b)
        return hi <= 32 and (hi - min(r, g, b)) <= 16

    seen = [[False] * width for _ in range(height)]
    queue = deque()
    for x in range(width):
        for y in (0, height - 1):
            if not seen[y][x] and background_like(x, y):
                seen[y][x] = True
                queue.append((x, y))
    for y in range(height):
        for x in (0, width - 1):
            if not seen[y][x] and background_like(x, y):
                seen[y][x] = True
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < width and 0 <= ny < height and not seen[ny][nx] \
                    and background_like(nx, ny):
                seen[ny][nx] = True
                queue.append((nx, ny))
    filled = Image.new("L", (width, height), 255)
    fp = filled.load()
    for y in range(height):
        row = seen[y]
        for x in range(width):
            if row[x]:
                fp[x, y] = 0
    return filled


STEEL = (188, 188, 188)
GINGER = (228, 92, 16)
SKIN = (240, 208, 176)
NAVY = (0, 64, 88)
BLACK = (0, 0, 0)


def emphasise_frame(frame):
    """Lane 3 hand touch up on one converted 24x32 frame.

    Four rules, palette colours only, transparent targets except the
    beard rule (transparent or navy) and the shaft rule (also navy),
    side margin respected (x in 1..22):
      1. (Removed in lane 3 testing: 1 px steel dilation merged the
         diagonal prongs into one grey block, vision confirmed, so
         no dilation is applied. Prongs keep their black gaps.)
      2. Prong lengthening: steel in the top 12 rows grows 2 px
         upward into transparent, so prong tips that shrank to
         2 or 3 px (poses 2 and 3) read as prongs again.
      3. Black components of size 4 or more that touch steel get a
         1 px steel outline into transparent (the flintlock barrel
         beside its steel lock, readable on a black canvas).
      4. Shaft completion: the prong centre column (median x of the
         steel in the top 12 rows) is filled with steel into
         transparent or navy pixels below the prongs, so a shaft
         that averaged away in the shrink (pose 2) or hides behind
         the torso reads as a continuous line again.
      5. Pistol blackening: a horizontal brown run of 4 or more
         whose end touches transparent (the barrel projecting past
         the body) is recoloured black, so the flintlock reads
         black instead of brown. Coat and belt browns, whose runs
         end inside the figure, are untouched.
      6. Ginger touching skin (the beard) grows 1 px downward into
         transparent or navy, twice, so the beard mass sits below
         the chin instead of merging into the hair.
    The frame is then passed through make_r3_art._enforce_local, so
    NES tile legality (3 colours per 8x8 tile plus transparent) is
    restored by the same local solver the conversion already uses.
    Returns (frame, counts_dict).
    """
    import make_r3_art as r3

    width, height = frame.size
    px = frame.load()

    def stamp(x, y, col):
        px[x, y] = col + (255,)
        return True

    def inside(x, y):
        return 1 <= x <= width - 2 and 0 <= y < height

    def is_col(x, y, col):
        return px[x, y][3] > 128 and px[x, y][:3] == col

    def is_clear(x, y):
        return px[x, y][3] <= 128

    steel_pts = [(x, y) for y in range(height) for x in range(width)
                 if is_col(x, y, STEEL)]
    steel_set = set(steel_pts)
    steel_added = 0

    # Prong lengthening: top steel grows 2 px up into transparent.
    prong_added = 0
    for x, y in steel_pts:
        if y >= 12:
            continue
        for ny in (y - 1, y - 2):
            if inside(x, ny) and is_clear(x, ny):
                stamp(x, ny, STEEL)
                prong_added += 1

    # Black components touching steel.
    unseen = {(x, y) for y in range(height) for x in range(width)
              if is_col(x, y, BLACK)}
    outline_added = 0
    while unseen:
        start = unseen.pop()
        queue = deque([start])
        pts = [start]
        while queue:
            x, y = queue.popleft()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) in unseen:
                    unseen.remove((nx, ny))
                    queue.append((nx, ny))
                    pts.append((nx, ny))
        touches_steel = any(
            inside(x + dx, y + dy) and is_col(x + dx, y + dy, STEEL)
            for x, y in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        if len(pts) < 4 or not touches_steel:
            continue
        for x, y in pts:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if inside(nx, ny) and is_clear(nx, ny):
                        stamp(nx, ny, STEEL)
                        outline_added += 1

    # Shaft completion: prong centre column below the prongs.
    top_steel = [(x, y) for y in range(min(12, height)) for x in range(width)
                 if is_col(x, y, STEEL)]
    shaft_added = 0
    if len(top_steel) >= 2:
        xs = sorted(x for x, _y in top_steel)
        shaft_x = xs[len(xs) // 2]
        y0 = max(y for _x, y in top_steel) + 1
        for y in range(y0, height):
            if inside(shaft_x, y) and (is_clear(shaft_x, y)
                                       or is_col(shaft_x, y, NAVY)):
                stamp(shaft_x, y, STEEL)
                shaft_added += 1

    # Pistol blackening: brown barrel runs projecting past the body.
    BROWN = (80, 48, 0)
    pistol_added = 0
    for y in range(height):
        x = 0
        while x < width:
            if not is_col(x, y, BROWN):
                x += 1
                continue
            x0 = x
            while x < width and is_col(x, y, BROWN):
                x += 1
            run = list(range(x0, x))
            if len(run) < 4:
                continue
            ends_clear = (x < width and is_clear(x, y)) \
                or (len(run) >= 5 and x0 >= 15)
            if not ends_clear:
                continue
            for rx in run:
                stamp(rx, y, BLACK)
                pistol_added += 1

    # Beard: ginger touching skin grows down 1 px, twice.
    beard_added = 0
    for _pass in range(2):
        ginger_pts = [(x, y) for y in range(height) for x in range(width)
                      if is_col(x, y, GINGER)]
        for x, y in ginger_pts:
            touches_skin = any(
                inside(x + dx, y + dy) and is_col(x + dx, y + dy, SKIN)
                for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                if (dx, dy) != (0, 0))
            if not touches_skin:
                continue
            for dx in (-1, 0, 1):
                nx, ny = x + dx, y + 1
                if inside(nx, ny) and (is_clear(nx, ny)
                                       or is_col(nx, ny, NAVY)):
                    stamp(nx, ny, GINGER)
                    beard_added += 1
    counts = {"prongs_lengthened": prong_added,
              "pistol_outlined": outline_added,
              "shaft_completed": shaft_added,
              "pistol_blackened": pistol_added,
              "beard_grown": beard_added}
    frame = r3._enforce_local(frame)
    return frame, counts


def pose_bands(mask):
    """Seven (x0, x1, y0, y1) pose boxes from equal width bands with
    boundaries snapped to the emptiest column nearby."""
    width, height = mask.size
    fp = mask.load()
    occ = [sum(1 for y in range(height) if fp[x, y] > 0) for x in range(width)]
    filled_xs = [x for x in range(width) if occ[x] > 0]
    x0, x1 = filled_xs[0], filled_xs[-1] + 1
    bounds = [x0]
    span = (x1 - x0) / 7.0
    for k in range(1, 7):
        ideal = int(round(x0 + span * k))
        lo, hi = max(x0, ideal - 40), min(x1, ideal + 40)
        bounds.append(min(range(lo, hi), key=lambda x: occ[x]))
    bounds.append(x1)
    poses = []
    for k in range(7):
        sub = mask.crop((bounds[k], 0, bounds[k + 1], height))
        bbox = sub.getbbox()
        if bbox is None:
            raise ValueError("empty pose band %d" % k)
        poses.append((bounds[k] + bbox[0], bounds[k] + bbox[2],
                      bbox[1], bbox[3]))
    return poses


def convert():
    import sprite_pipe
    import make_r3_art as r3
    from make_r3_art import PERCY_BOSS_PALETTE

    strip = Image.open(STRIP).convert("RGBA")
    mask = figure_mask(strip)
    poses = pose_bands(mask)

    strip_rgba = strip.copy()
    strip_rgba.putalpha(mask)
    box = Image.Resampling.BOX
    nearest = Image.Resampling.NEAREST
    sheet = Image.new("RGBA", (168, 32), (0, 0, 0, 0))
    for k, (px0, px1, py0, py1) in enumerate(poses):
        cut = strip_rgba.crop((px0, py0, px1, py1))
        scale = min(32.0 / cut.height, 22.0 / cut.width)
        tw = max(1, round(cut.width * scale))
        th = max(1, round(cut.height * scale))
        mid = cut.resize((tw * 3, th * 3), box)
        mid, _info = sprite_pipe.quantise(mid, PERCY_BOSS_PALETTE,
                                          max_colours=9)
        small = mid.resize((tw, th), nearest)
        frame = Image.new("RGBA", (24, 32), (0, 0, 0, 0))
        frame.paste(small, (1 + (22 - tw) // 2, 32 - th), small)
        frame, _info = sprite_pipe.quantise(frame, PERCY_BOSS_PALETTE,
                                            max_colours=9)
        dominant_before = r3._dominant(frame)
        frame = r3._enforce_local(frame)
        dominant_after = r3._dominant(frame)
        # Lane 3 guard: the restore only protects the navy uniform.
        # Without the guard, a frame whose dominant flips to steel
        # under thickening would have every steel pixel recoloured.
        if dominant_before == NAVY and dominant_after \
                and dominant_after != NAVY:
            frame = r3._recolour(frame, dominant_after, dominant_before)
            frame = r3._enforce_local(frame)
        frame, touch = emphasise_frame(frame)
        print("frame", k, "touchup", touch)
        sheet.paste(frame, (k * 24, 0), frame)
        counts = Counter(p[:3] for p in frame.getdata() if p[3] > 128)
        print("frame", k, "size", (tw, th), "colours",
              counts.most_common(9))
    return sheet


def main():
    sheet = convert()
    import nes_check
    chosen, _why = nes_check.palette_path(ROOT)
    palette = nes_check.load_palette(chosen)
    report = nes_check.check(sheet, "sprite", palette)
    print("nes_check", report["ok"], report.get("colours"))
    if not report["ok"]:
        for line in nes_check.describe(report, "percy_battle_r15"):
            print(line)
        return 1
    sheet.save(DST)
    print("wrote", DST, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
