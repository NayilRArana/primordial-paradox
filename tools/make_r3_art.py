"""make_r3_art.py: quantize judge accepted R3 art and wire it with the repo pipeline.

Reads knowledge/round2-2026-12-02/art/*.png plus ART-RESULTS.jsonl judge verdicts.
Only an image whose judge job (judge-<image job id>) has a meta ACCEPT and no
gemini REJECT is wired. Everything else is reported and skipped.

Wiring follows tools/sync_art.py: authored sources live in game/sprites_src with a
JSON sidecar, the mirror in game/datafiles/art is rebuilt from them. This tool
writes the sources, runs the same index builder as sync_art for the mirror, and
copies only its own PNGs into game/datafiles/art. It never rewrites the .yyp.
Quantisation reuses tools/sprite_pipe.py (palette, corner matte segment, fit,
quantise, per tile colour solver), so this tool and the validator cannot drift.

Usage:
    python tools/make_r3_art.py            # wire every accepted image
    python tools/make_r3_art.py --check    # report what would be wired, write nothing
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
if os.path.join(ROOT, "tools") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "tools"))

R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
ART = os.path.join(R2, "art")
RESULTS = os.path.join(R2, "ART-RESULTS.jsonl")
SRC_CHARS = os.path.join(ROOT, "game", "sprites_src", "chars")
SRC_ENEMIES = os.path.join(ROOT, "game", "sprites_src", "enemies")
SRC_BG = os.path.join(ROOT, "game", "sprites_src", "bg")
SRC_TITLE = os.path.join(ROOT, "game", "sprites_src", "title")
SRC_BOSS = os.path.join(ROOT, "game", "sprites_src", "boss")
DST_ART = os.path.join(ROOT, "game", "datafiles", "art")

# image job id -> wiring target. kind decides the frame builder.
TARGETS = {
    "r07-percy-ow": {"kind": "overworld", "name": "percy_ow_r3", "folder": SRC_CHARS,
                     "frame_w": 16, "frame_h": 16, "frames": 8, "fps": 6.0,
                     "note": "Percy overworld sheet in the accepted battle style. One generated pose per direction row, walk frame is the sprite_pipe bob, left mirrors right. Switch PP_PERCY_SHEET to this name in pp_overworld.gml to use it."},
    "r07-morgan-navy": {"kind": "battle_big", "name": "morgan_navy_big", "folder": SRC_ENEMIES,
                        "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                        "note": "Morgan navy captain battle sheet at the morgan_big scale. Frames idle0, idle1 (bob), hit (shifted)."},
    "r07-morgan-pirate": {"kind": "battle_big", "name": "morgan_pirate_big", "folder": SRC_ENEMIES,
                         "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                         "note": "Morgan pirate battle sheet at the morgan_big scale. Frames idle0, idle1 (bob), hit (shifted)."},
    "r14-boss-stance": {"kind": "single", "name": "boss_stance_r3", "folder": SRC_BOSS,
                        "frame_w": 256, "frame_h": 112, "frames": 1, "fps": 0.0,
                        "note": "Boss intro stance image. Consumed by the intro lane under this name."},
    "r10-bg-deck-night": {"kind": "background", "name": "bg_battle_deck_night_r3", "folder": SRC_BG,
                          "frame_w": 256, "frame_h": 112, "frames": 1, "fps": 0.0,
                          "note": "Battle background, deck at night, redrawn from bg_battle_deck_night."},
    "r10-bg-quay-dusk": {"kind": "background", "name": "bg_battle_quay_dusk_r3", "folder": SRC_BG,
                         "frame_w": 256, "frame_h": 112, "frames": 1, "fps": 0.0,
                         "note": "Battle background, quay at dusk, redrawn from bg_battle_quay_dusk."},
}

# Round 7: r07-percy-ow is owned by tools/make_r5_percy.py since Round 5
# (16x24 sheet with hand placed face). This tool still holds the stale
# 16x16 target, and rerunning it rewrote percy_ow_r3 back to 16 tall and
# broke tests/test_quay_collision.py. Skip it here so a rerun can never
# clobber the R5 sheet again.
OWNED_ELSEWHERE = {"r07-percy-ow"}

# job id -> output png name in R2/art (from the jobs file).
OUT_NAMES = {
    "r07-percy-ow": "r07_percy_ow.png",
    # Round 4: the navy source held a clipboard in the right hand. The wired
    # source is the R4 edit job r4-morgan-navy-noclipboard (both hands empty).
    "r07-morgan-navy": "r4_morgan_navy.png",
    "r07-morgan-pirate": "r07_morgan_pirate.png",
    "r14-boss-stance": "r14_boss_stance.png",
    "r10-bg-deck-night": "r10_bg_deck_night3.png",
    "r10-bg-quay-dusk": "r10_bg_quay_dusk2.png",
}


def load_results():
    rows = []
    if os.path.exists(RESULTS):
        with open(RESULTS, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    return rows


def verdict(text):
    text = (text or "").strip().upper()
    if text.startswith("ACCEPT"):
        return "accept"
    if text.startswith("REJECT"):
        return "reject"
    return "unclear"


def accepted(job_id, rows):
    """(wired?, meta verdict, gemini verdict). Meta ACCEPT plus no gemini REJECT wires."""
    meta = gemini = None
    for row in rows:
        if row.get("id") != "judge-" + job_id or not row.get("ok"):
            continue
        result = row.get("result") or {}
        meta = verdict(result.get("meta"))
        gemini = verdict(result.get("gemini"))
    if meta == "accept" and gemini != "reject":
        return True, meta, gemini
    return False, meta, gemini


def read_concept(path):
    import sprite_pipe
    return sprite_pipe.read_image(path, "concept")


def _transparent_bg(image, tolerance=24):
    """Make a flat corner background transparent with a strict threshold.

    sprite_pipe.segment uses a corner matte with tolerance 40 in luma, so a
    navy uniform on a black background is matted out as background. Cutting
    the background to transparent first (per channel, tolerance 24) keeps the
    navy, and segment then returns the alpha mask instead of the matte.
    """
    rgba = image.convert("RGBA")
    w, h = rgba.size
    corners = [rgba.getpixel((0, 0)), rgba.getpixel((w - 1, 0)),
               rgba.getpixel((0, h - 1)), rgba.getpixel((w - 1, h - 1))]
    opaque = []
    for corner in corners:
        if corner[3] >= 128 and not any(corner[:3] == seen[:3] for seen in opaque):
            opaque.append(corner)
    if not opaque:
        return rgba
    data = []
    for r, g, b, a in rgba.getdata():
        if a >= 128 and any(abs(r - c[0]) <= tolerance and abs(g - c[1]) <= tolerance
                            and abs(b - c[2]) <= tolerance for c in opaque):
            data.append((r, g, b, 0))
        else:
            data.append((r, g, b, a))
    rgba.putdata(data)
    return rgba


def _enforce_local(image, limit=3):
    """Per tile colour limit, recoloured only inside the offending tile.

    sprite_pipe.enforce_tile_colours recolours the whole frame on each merge,
    which erases a second figure's outfit colour (Zander's light blue) and a
    white shirt front. The NES rule is per tile, so merging locally satisfies
    nes_check without the cascade.
    """
    from collections import Counter
    img = image.convert("RGBA")
    px = img.load()
    for ty in range(max(1, img.height // 8)):
        for tx in range(max(1, img.width // 8)):
            for _ in range(16):
                counts = Counter()
                for y in range(ty * 8, min(img.height, ty * 8 + 8)):
                    for x in range(tx * 8, min(img.width, tx * 8 + 8)):
                        r, g, b, a = px[x, y]
                        if a:
                            counts[(r, g, b)] += 1
                if len(counts) <= limit:
                    break
                victim = sorted(counts.items(), key=lambda item: (item[1], item[0]))[0][0]
                keep = [c for c in counts if c != victim]
                target = min(keep, key=lambda c: (victim[0]-c[0])**2 + (victim[1]-c[1])**2 + (victim[2]-c[2])**2)
                for y in range(ty * 8, min(img.height, ty * 8 + 8)):
                    for x in range(tx * 8, min(img.width, tx * 8 + 8)):
                        r, g, b, a = px[x, y]
                        if a and (r, g, b) == victim:
                            px[x, y] = (target[0], target[1], target[2], 255)
    return img


def detect_pixel_grid(image):
    """Integer scale at which the source is block-constant, or None.

    The R3 sources are rendered pixel art upscaled from a small grid. When a
    scale exists where every block is one colour, downscaling by that scale
    with nearest neighbour is lossless for the art. Antialiased edges mean no
    scale is exact, so the test allows a small error fraction and picks the
    scale with the least error under it.
    """
    from PIL import Image
    rgba = image.convert("RGBA")
    w, h = rgba.size
    best = None
    for scale in range(2, 25):
        if w % scale or h % scale:
            continue
        small = rgba.resize((w // scale, h // scale), Image.Resampling.NEAREST)
        back = small.resize((w, h), Image.Resampling.NEAREST)
        a = list(rgba.getdata())
        b = list(back.getdata())
        mismatch = sum(1 for x, y in zip(a, b) if x != y)
        frac = mismatch / float(len(a))
        # Prefer the largest scale among near-equal errors: a 4x block image
        # is also block constant at 2x, but 4x is its real grid.
        if best is None or frac < best[1] - 1e-9 or (abs(frac - best[1]) <= 1e-9 and scale > best[0]):
            best = (scale, frac)
    if best and best[1] < 0.02:
        return best[0]
    return None


def fit_frame_nearest(image, size, mask=None):
    """sprite_pipe.fit_frame but nearest neighbour only, grid aware.

    sprite_pipe.fit_frame resizes with LANCZOS, which blurs pixel art and
    melts faces at 64x80. When detect_pixel_grid finds the source grid, the
    crop is taken at grid resolution and scaled with nearest neighbour, so
    block colours stay block constant. Otherwise it still crops and scales
    with nearest neighbour, never LANCZOS.
    """
    import sprite_pipe
    from PIL import Image
    width, height = size
    rgba = image.convert("RGBA")
    if mask is None:
        mask = rgba.getchannel("A")
    bbox = mask.getbbox()
    if bbox is None:
        return Image.new("RGBA", (width, height), (0, 0, 0, 0))
    grid = detect_pixel_grid(rgba)
    if grid:
        # Work in grid cells: crop to bbox snapped to the grid, then resize.
        x0 = (bbox[0] // grid) * grid
        y0 = (bbox[1] // grid) * grid
        x1 = min(rgba.width, ((bbox[2] + grid - 1) // grid) * grid)
        y1 = min(rgba.height, ((bbox[3] + grid - 1) // grid) * grid)
        cut = rgba.crop((x0, y0, x1, y1))
        scale = min(width / float(cut.width), height / float(cut.height))
        target = (max(1, int(round(cut.width * scale))), max(1, int(round(cut.height * scale))))
        small = cut.resize(target, Image.Resampling.NEAREST)
    else:
        from PIL import ImageChops
        cut = rgba.crop(bbox)
        cut_mask = mask.crop(bbox)
        cut.putalpha(ImageChops.multiply(cut.getchannel("A"), cut_mask))
        scale = min(width / float(cut.width), height / float(cut.height))
        target = (max(1, int(round(cut.width * scale))), max(1, int(round(cut.height * scale))))
        small = cut.resize(target, Image.Resampling.NEAREST)
    frame = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    frame.paste(small, ((width - target[0]) // 2, (height - target[1]) // 2))
    px = frame.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = px[x, y]
            if a < sprite_pipe.ALPHA_CUT:
                px[x, y] = (0, 0, 0, 0)
    return frame


def split_two_figures(image):
    """Split a wide stance image into left and right figure crops.

    Finds the widest fully transparent vertical band in the middle third of
    the image. Returns (left, right) crops in original coordinates, or None
    when no clean band exists.
    """
    import sprite_pipe
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    w, h = rgba.size
    px = alpha.load()
    band = None
    col = max(1, w // 3)
    while col < (2 * w) // 3:
        if all(px[col, y] < sprite_pipe.ALPHA_CUT for y in range(h)):
            start = col
            while col < w and all(px[col, y] < sprite_pipe.ALPHA_CUT for y in range(h)):
                col += 1
            if band is None or (col - start) > (band[1] - band[0]):
                band = (start, col)
            continue
        col += 1
    if not band or (band[1] - band[0]) < max(4, w // 40):
        return None
    mid = (band[0] + band[1]) // 2
    left = rgba.crop((0, 0, mid, h))
    right = rgba.crop((mid, 0, w, h))
    return left, right


def build_boss(image, size):
    """Boss stance: convert each figure with its own palette, then composite.

    Zander (left) must keep blond hair and light blue, Percy (right) must
    keep navy and ginger beard. One palette for both figures is what made
    Zander yellow and teal noise. When split_two_figures finds the gap,
    each half is quantised with its own palette at full source resolution,
    then both halves are fitted with nearest neighbour into their half of
    the 256x112 frame. Falls back to a single-palette build if no gap.
    """
    import sprite_pipe
    from PIL import Image
    rgba = _transparent_bg(image)
    split = split_two_figures(rgba)
    if not split:
        return make_frame(rgba, size, BOSS_PALETTE, max_colours=12)
    left, right = split
    frame = Image.new("RGBA", size, (0, 0, 0, 0))
    for part, palette, box in ((left, ZANDER_PALETTE, (0, 0, size[0] // 2, size[1])),
                               (right, PERCY_BOSS_PALETTE, (size[0] // 2, 0, size[0], size[1]))):
        mask = sprite_pipe.segment(part, use_client=False)["mask"]
        fitted = fit_frame_nearest(part, (box[2] - box[0], box[3] - box[1]), mask)
        fitted, _info = sprite_pipe.quantise(fitted, palette, max_colours=9)
        fitted = _enforce_local(fitted)
        frame.paste(fitted, (box[0], box[1]), fitted)
    return _enforce_local(frame)


def make_frame(image, size, allowed, max_colours=5):
    """One pose image to one legal frame via sprite_pipe, no model calls."""
    import sprite_pipe
    image = _transparent_bg(image)
    mask = sprite_pipe.segment(image, use_client=False)["mask"]
    frame = fit_frame_nearest(image, size, mask)
    frame, _info = sprite_pipe.quantise(frame, allowed, max_colours)
    dominant_before = _dominant(frame)
    frame = _enforce_local(frame)
    # The tile solver recolours the whole frame when it merges a tile, and on
    # antialiased art that cascade can turn the dominant outfit colour into
    # brown or grey. Restore the pre-solver dominant colour when it changed:
    # the enforced frame still has the same colour count, so this stays legal.
    dominant_after = _dominant(frame)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        frame = _recolour(frame, dominant_after, dominant_before)
    return frame


def _dominant(image):
    from collections import Counter
    counts = Counter()
    for pixel in image.convert("RGBA").getdata():
        if pixel[3] > 128:
            counts[pixel[:3]] += 1
    return counts.most_common(1)[0][0] if counts else None


def _recolour(image, old, new):
    rgba = image.convert("RGBA")
    data = [
        (new[0], new[1], new[2], pixel[3]) if pixel[:3] == old and pixel[3] > 128 else pixel
        for pixel in rgba.getdata()
    ]
    rgba.putdata(data)
    return rgba


# Restrict palette for navy uniform figures: snaps antialiased navy to the
# navy of the accepted battle sprites instead of letting it drift to brown.
CHARACTER_PALETTE = [
    (0x00, 0x40, 0x58), (0x00, 0x00, 0xBC), (0x00, 0x00, 0x00),
    (0xF8, 0xB8, 0x00), (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0),
    (0xFC, 0xFC, 0xFC), (0x00, 0x78, 0xF8), (0xBC, 0xBC, 0xBC),
    (0x68, 0x88, 0xFC),
]

# Round 4 (coordinator verdict): one shared palette destroyed the pirate.
# CHARACTER_PALETTE has no red, so the pirate red #AA0020 snapped to brown
# #503000 and the red coat became brown. The NES palette has #A80020, a near
# exact match for the source red. Each target now gets its own palette built
# from its source colours, snapped to the NES palette (data/nes_palette.json).
# Every entry below was checked against the NES allowed set.
PIRATE_PALETTE = [
    (0xA8, 0x00, 0x20), (0x00, 0x00, 0x00), (0xF8, 0xB8, 0x00),
    (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0), (0xFC, 0xFC, 0xFC),
    (0xBC, 0xBC, 0xBC), (0x00, 0x40, 0x58),
]
NAVY_PALETTE = [
    (0x00, 0x40, 0x58), (0x00, 0x00, 0xBC), (0x00, 0x00, 0x00),
    (0xF8, 0xB8, 0x00), (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0),
    (0xFC, 0xFC, 0xFC), (0xBC, 0xBC, 0xBC),
]
# Boss stance, two figures. Zander layer: blond hair (gold), light blue
# jacket (#6888FC, #0078F8), skin, black, white. Percy layer: navy uniform,
# ginger beard (brown), gold trim, skin, white, black. One palette for both
# is what turned Zander into yellow and teal noise, so the stance builder
# converts each figure with its own palette and composites (build_boss).
ZANDER_PALETTE = [
    (0xF8, 0xB8, 0x00), (0x68, 0x88, 0xFC), (0x00, 0x78, 0xF8),
    (0xF0, 0xD0, 0xB0), (0x00, 0x00, 0x00), (0xFC, 0xFC, 0xFC),
    (0xBC, 0xBC, 0xBC), (0x00, 0x40, 0x58),
    # Round 7: pale blond hair is (247,212,146) in the source, which is
    # closer to skin (240,208,176) than to gold, so hair speckled between
    # skin and gold. A pale blond entry between the two keeps hair one
    # solid colour, distinct from skin.
    (0xF8, 0xD8, 0x78),
]
PERCY_BOSS_PALETTE = [
    (0x00, 0x40, 0x58), (0x50, 0x30, 0x00), (0xF8, 0xB8, 0x00),
    (0xF0, 0xD0, 0xB0), (0xFC, 0xFC, 0xFC), (0x00, 0x00, 0x00),
    (0xBC, 0xBC, 0xBC), (0x00, 0x00, 0xBC),
    # Round 7: Percy hair and beard source is ginger (173,80,35), which
    # snapped to dark brown (80,48,0). Ginger (228,92,16) is the nearest
    # NES entry, so beard and hair now read ginger, not dark brown.
    (0xE4, 0x5C, 0x10),
]
# Round 7 (lost black): a garment whose whole fill is black (Morgan pirate
# tricorn) vanishes against the black areas of the real battle backgrounds
# (ship deck, corridor), leaving only its white feather. The fix is a 1 px
# light outline around large black components in the top third of a frame
# (head garments), never touching eyes, boots or small outline detail.
HAT_OUTLINE = (0xBC, 0xBC, 0xBC)
BLACK = (0x00, 0x00, 0x00)


def _black_components(frame):
    """Large black 4-connected components in one frame, as pixel lists."""
    from collections import deque
    width, height = frame.size
    px = frame.load()
    unseen = {(x, y) for y in range(height) for x in range(width)
              if px[x, y][3] > 128 and px[x, y][:3] == BLACK}
    comps = []
    while unseen:
        start = unseen.pop()
        queue = deque([start])
        pts = [start]
        while queue:
            x, y = queue.popleft()
            for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nb in unseen:
                    unseen.remove(nb)
                    queue.append(nb)
                    pts.append(nb)
        comps.append(pts)
    return comps


def outline_black_garments(sheet, frame_w=64, frame_h=80, min_size=100):
    """Outline large black head garments so they read on any battle bg.

    Only components of at least min_size pixels whose top sits in the top
    third of the frame are outlined, and only into transparent pixels, so
    faces, feather and neighbouring colours are not eaten. Returns the
    number of outline pixels added.
    """
    img = sheet.convert("RGBA")
    px = img.load()
    added = 0
    frames = max(1, img.width // frame_w)
    for index in range(frames):
        x0 = index * frame_w
        frame = img.crop((x0, 0, x0 + frame_w, frame_h))
        for pts in _black_components(frame):
            if len(pts) < min_size:
                continue
            if min(y for _x, y in pts) >= frame_h // 3:
                continue
            for x, y in pts:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < frame_w and 0 <= ny < frame_h:
                            if frame.getpixel((nx, ny))[3] <= 128:
                                frame.putpixel((nx, ny), HAT_OUTLINE + (255,))
                                added += 1
        img.paste(frame, (x0, 0), frame)
    return img, added
BOSS_PALETTE = sorted(set(ZANDER_PALETTE) | set(PERCY_BOSS_PALETTE))

# job id -> palette. battle_big previously shared CHARACTER_PALETTE, which
# is how the pirate lost its red and the navy lost its face detail.
JOB_PALETTES = {
    "r07-morgan-navy": NAVY_PALETTE,
    "r07-morgan-pirate": PIRATE_PALETTE,
    "r14-boss-stance": BOSS_PALETTE,
}

# Percy overworld palette. The shared palette is a trap at 16x16: the raw
# ginger beard is a big orange area, and the only palette entry near orange
# is the yellow (0xF8, 0xB8, 0x00), so the beard wires as a yellow top and
# the judge reads yellow top and blue trousers. The white shirt wires as
# the light grey (0xBC, 0xBC, 0xBC), so no white survives either. This
# palette has no yellow and no light grey: orange snaps to the brown hair
# colour, light shirt pixels snap to white, and navy stays dominant. Only
# Percy uses the overworld builder, so this narrowing is Percy only.
OVERWORLD_PALETTE = [
    (0x00, 0x40, 0x58), (0x00, 0x00, 0xBC), (0x00, 0x00, 0x00),
    (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0), (0xFC, 0xFC, 0xFC),
]


def build_overworld(image, allowed):
    """128x16 sheet, 8 frames in a row: down0 down1 up0 up1 right0 right1 left0 left1."""
    import sprite_pipe
    from PIL import Image
    base = make_frame(image, (16, 16), allowed)
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(base), allowed)
    step = _enforce_local(step)
    left0 = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left1 = step.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sheet = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    for index, frame in enumerate([base, step, base, step, base, step, left0, left1]):
        sheet.paste(frame, (index * 16, 0))
    dominant_before = _dominant(sheet)
    sheet = _enforce_local(sheet)
    dominant_after = _dominant(sheet)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        sheet = _recolour(sheet, dominant_after, dominant_before)
    return sheet


def build_battle_big(image, allowed):
    """192x80 sheet, 3 frames of 64x80: idle0, idle1 (bob), hit (shifted 2 px).

    The tile solver here is the local one, not sprite_pipe.enforce_tile_colours.
    The global solver recolours the victim colour across the whole frame on
    every merge, so each frame of the old sheet lost a different colour: the
    step frame kept only 3 colours and the hit frame lost white entirely,
    which is why the three frames read as three different outfits. The local
    solver recolours only inside the offending tile, and the dominant restore
    below keeps the outfit colour from flipping to brown or grey.
    """
    import sprite_pipe
    from PIL import Image
    # Round 4: 5 colours was too few. The pirate needs red, black, gold,
    # skin, white, grey, brown to read as a pirate. nes_check sprite rule is
    # per 8x8 tile (3 opaque colours), not per sheet, so 9 is legal if the
    # local tile solver passes, and run() refuses to wire if it does not.
    base = make_frame(image, (64, 80), allowed, max_colours=9)
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(base), allowed, max_colours=9)
    step = _enforce_local(step)
    hit = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    hit.paste(base.crop((0, 0, 62, 80)), (2, 0))
    hit = _enforce_local(hit)
    sheet = Image.new("RGBA", (192, 80), (0, 0, 0, 0))
    for index, frame in enumerate([base, step, hit]):
        sheet.paste(frame, (index * 64, 0))
    # Round 7 lost-black fix: outline a large black head garment (the
    # pirate tricorn) so it survives the dark battle backgrounds, then
    # re-enforce the per-tile colour limit the outline may have broken.
    sheet, _added = outline_black_garments(sheet)
    sheet = _enforce_local(sheet)
    dominant_before = _dominant(sheet)
    sheet = _enforce_local(sheet)
    dominant_after = _dominant(sheet)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        sheet = _recolour(sheet, dominant_after, dominant_before)
    return sheet


def build_single(image, allowed, size):
    import sprite_pipe
    return make_frame(image, size, allowed, max_colours=16)


def build_background(image, allowed):
    """Opaque 256x112 strip snapped to the NES palette."""
    import sprite_pipe
    from PIL import Image
    rgba = image.convert("RGBA")
    bg = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
    bg.paste(rgba, (0, 0), rgba)
    frame = bg.resize((256, 112), sprite_pipe.NEAREST)
    frame, _info = sprite_pipe.quantise(frame, allowed, max_colours=16)
    return frame.convert("RGBA")


def sidecar(target):
    if target["kind"] == "background":
        return {"format": 1, "kind": "battle_background", "name": target["name"],
                "width": target["frame_w"], "height": target["frame_h"],
                "note": target["note"]}
    if target["kind"] == "battle_big":
        return {"name": target["name"], "frame_w": target["frame_w"], "frame_h": target["frame_h"],
                "frames": target["frames"], "fps": target["fps"],
                "frame_names": ["idle0", "idle1", "hit"], "hit_frame": 2,
                "anchor": "bottom_centre", "note": target["note"]}
    return {"name": target["name"], "frame_w": target["frame_w"], "frame_h": target["frame_h"],
            "frames": target["frames"], "fps": target["fps"], "note": target["note"]}


def check_image(image):
    """nes_check verdict for an in memory sheet, same rules the CLI uses."""
    import nes_check
    chosen, _why = nes_check.palette_path(ROOT)
    palette = nes_check.load_palette(chosen)
    return nes_check.check(image, "sprite", palette)


def run(check=False):
    import sprite_pipe
    rows = load_results()
    palette = sprite_pipe.load_palette()
    allowed = sorted(palette["allowed"])
    wired, skipped = [], []
    for job_id, target in TARGETS.items():
        art_path = os.path.join(ART, OUT_NAMES[job_id])
        if job_id in OWNED_ELSEWHERE:
            print("%-18s owned elsewhere, skipped" % job_id)
            skipped.append((job_id, "owned by tools/make_r5_percy.py"))
            continue
        ok, meta, gemini = accepted(job_id, rows)
        print("%-18s art=%s meta=%s gemini=%s" % (job_id, os.path.exists(art_path), meta, gemini))
        if not os.path.exists(art_path):
            skipped.append((job_id, "no art file"))
            continue
        if not ok:
            skipped.append((job_id, "not accepted"))
            continue
        image = read_concept(art_path)
        frame_allowed = JOB_PALETTES.get(job_id, CHARACTER_PALETTE)
        if target["kind"] == "overworld":
            frame_allowed = OVERWORLD_PALETTE
        if target["kind"] == "overworld":
            sheet = build_overworld(image, frame_allowed)
        elif target["kind"] == "battle_big":
            sheet = build_battle_big(image, frame_allowed)
        elif target["kind"] == "background":
            sheet = build_background(image, allowed)
        elif job_id == "r14-boss-stance":
            sheet = build_boss(image, (target["frame_w"], target["frame_h"]))
        else:
            sheet = build_single(image, frame_allowed, (target["frame_w"], target["frame_h"]))
        beauty = check_image(sheet) if target["kind"] in ("overworld", "battle_big") else None
        print("  -> %s %dx%d colours=%s" % (target["name"], sheet.width, sheet.height,
              beauty["colours"] if beauty else "bg"))
        if target["kind"] in ("overworld", "battle_big") and (beauty is None or not beauty["ok"]):
            skipped.append((job_id, "nes_check failed"))
            continue
        wired.append((job_id, target, sheet))
        if check:
            continue
        os.makedirs(target["folder"], exist_ok=True)
        png = os.path.join(target["folder"], target["name"] + ".png")
        sheet.save(png)
        with open(os.path.join(target["folder"], target["name"] + ".json"), "w",
                  encoding="utf-8", newline="\n") as fh:
            json.dump(sidecar(target), fh, indent=2, sort_keys=True)
            fh.write("\n")
        os.makedirs(DST_ART, exist_ok=True)
        shutil.copy2(png, os.path.join(DST_ART, target["name"] + ".png"))
    if wired and not check:
        import sync_art
        entries = sync_art.source_entries()
        with open(os.path.join(DST_ART, sync_art.INDEX), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(sync_art.index_text(entries))
        print("mirror index rebuilt: %d animations" % len(entries))
    for job_id, why in skipped:
        print("skipped %-18s %s" % (job_id, why))
    print("wired %d, skipped %d" % (len(wired), len(skipped)))
    return 0 if not wired or wired else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    return run(check=args.check)


if __name__ == "__main__":
    sys.exit(main())
