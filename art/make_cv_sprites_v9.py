"""
CV-style battle sprites v9: distinct silhouettes per character.

Key principle from CV study: each character's SILHOUETTE ENVELOPE must be
visibly different. The outer boundary shape, not color, is what makes
characters distinguishable at NES resolution.

Percy:  RIGID RECTANGLE with wide epaulettes (navy uniform)
Konrad: NATURAL TAPER, blazer hem visible (blazer/shirt)
Zander: TOP-HEAVY TRAPEZOID, puffy bomber (oversized bomber jacket)
Hadrian: NARROW COLUMN, slim and elegant (tailored suit)

Width targets at torso (pixels):
  Zander 16 > Percy 14 > Konrad 12 > Hadrian 10
"""
import sys, json
from pathlib import Path
from PIL import Image

# D=outline(1), O=body(2), S=accent(3), .=transparent(0)

# Shared head: CV1 Simon upscale, identical for all
HEAD = [
    "........................",  # 0
    "............DDDD........",  # 1
    "...........DDDDDD.......",  # 2
    "..........DDDDSSD.......",  # 3: face skin
    "..........DDDOSOD.......",  # 4: face
    ".......DDDDDDOSSD.......",  # 5: jaw
]

# ====== PERCY: RIGID RECTANGLE, wide epaulettes ======
# Navy uniform: structured, angular, rigid vertical edges
# Epaulettes add 2px width at shoulders. No waist taper.
# S = gold accent (rank stripe on shoulder, button)
PERCY_BODY = [
    "....SDDOOOODDDDODD......",  # 6:  epaulette(S=gold) on left shoulder, wide
    "....DDDOOOOOOODDDDD.....",  # 7:  jacket chest, broad
    "....DDDOOOOOOOODDD......",  # 8:  jacket uniform, straight
    "....DDDOOSOOOODDDD......",  # 9:  gold button row (S), arm covered
    "....DDDOOOOOODDDDDD.....",  # 10: jacket body, straight edge maintained
    "....DDDDOOOOOODDDDDD....",  # 11: jacket continues, same width
    ".....DDDOOOODDDDODDD....",  # 12: jacket waist (no taper!)
    ".....DDDOOODDDOOODD.....",  # 13: jacket bottom hem
    "......DDDDDDDDDDDD......",  # 14: belt line
    "......DDDOODDOODD.......",  # 15: trousers begin
    "......DDDOODDOODD.......",  # 16: trousers (same width)
    "......DDDOODDDOODD......",  # 17: trousers
    "......DDDOOODDDOOOD.....",  # 18: trousers
    ".....DDDOOOODDOOOODD....",  # 19: trousers wide stance
    ".....DDDOOODDDDOOODD....",  # 20: trousers
    ".....DDDOODD..DDOODD....",  # 21: legs separate
    "......DDDOD....DDDDD....",  # 22: lower leg
    ".....DDDODD....DDDDD....",  # 23: boot top
    "....DDDOODD....DDOODD...",  # 24: boot (military, wider)
    "...DDDOODD.....DDOODD...",  # 25: boot
    "...DDOODD......DDOODD...",  # 26: boot
    "...DDOODD......DDOODD...",  # 27: boot
    "...DDOODD.....DDDOODDD..",  # 28: boot sole
    "...DDDODDD....DDDOODDD..",  # 29: boot sole
    "...DDDDDDD....DDDDDDD...",  # 30: boot bottom
    "........................",  # 31
]

# ====== KONRAD: NATURAL TAPER, blazer with shirt ======
# Blazer over open collar shirt, natural V-taper shoulders > waist
# S = shirt/skin peek at collar and hand
KONRAD_BODY = [
    "......DOOOOODDDDDD......",  # 6:  shoulder, natural width
    "......DDOOSOODDDD.......",  # 7:  blazer, open collar shirt(S)
    ".....DDDOOSOOOODD.......",  # 8:  blazer lapels, shirt shows
    ".....DDDOOOOOOODDD......",  # 9:  blazer closed below chest
    ".....DDDDOOOODDDDDD.....",  # 10: blazer, slight taper inward
    "......DDDOOOOODDDODD....",  # 11: blazer continues
    "......DDDOOOODDDODD.....",  # 12: blazer waist (tapered in)
    ".......DDDOODDDOOD......",  # 13: blazer hem ends here
    ".......DDDDDDDDDD.......",  # 14: belt
    ".......DDOODDOODD.......",  # 15: trousers begin (narrower than Percy)
    ".......DDOODDOODD.......",  # 16: trousers
    "......DDDOODDOOOD.......",  # 17: trousers
    "......DDDOODDDDOOD......",  # 18: trousers
    ".....DDDOOODDDOOODD.....",  # 19: trousers
    ".....DDDOOODDDDOODD.....",  # 20: trousers
    ".....DDDOODD..DDOODD....",  # 21: legs separate
    "......DDDOD....DDDOD....",  # 22: lower leg
    ".....DOODDD....DDDDD....",  # 23: shoe top
    "....DDOOOD......DOOOD...",  # 24: shoe
    "...DDOOOD.......DOOOD...",  # 25: shoe
    "...DOOOD........DOOOD...",  # 26: shoe
    "...DOOOD........DOOOD...",  # 27: shoe
    "...DOOOD.......DOOOOOD..",  # 28: shoe sole
    "...DOOOOD......DOOOOOOD.",  # 29: shoe sole
    "...DDDDDD......DDDDDDD..",  # 30: shoe bottom
    "........................",  # 31
]

# ====== ZANDER: TOP-HEAVY TRAPEZOID, oversized bomber ======
# Bomber jacket puffs out 2-3px wider than other chars on each side
# Ribbed hem creates sudden narrowing at waist, then narrow jeans below
# S = pale blue accent (zipper line)
ZANDER_BODY = [
    "...DDDOOOOOODDDODDDD....",  # 6:  WIDE shoulders (bomber oversized)
    "...DDDDOOOSOOODDDDDD....",  # 7:  bomber body, zipper(S), very wide
    "...DDDDDOOSOOOOODDD.....",  # 8:  bomber puffs out, zipper
    "...DDDDOOOSOOOOODDDD....",  # 9:  bomber maximum width, zipper line
    "...DDDDDOOOOOODDDDDD....",  # 10: bomber body still wide
    "....DDDDDOOOOODDDDDD....",  # 11: bomber starts narrowing at ribbing
    ".....DDDDDDDDDDDDDDD....",  # 12: ribbed hem (tight, all outline, sudden narrow)
    "......DDDOODDDDODD......",  # 13: hip under bomber, MUCH narrower
    ".......DDDDDDDDDD.......",  # 14: waistband
    ".......DDOODDOODD.......",  # 15: jeans begin (narrow)
    ".......DDOODDOODD.......",  # 16: jeans
    "......DDDOODDOOOD.......",  # 17: jeans
    "......DDDOODDDDOOD......",  # 18: jeans
    ".....DDDOOODDDOOODD.....",  # 19: jeans
    ".....DDDOOODDDDOODD.....",  # 20: jeans
    ".....DDDOODD..DDOODD....",  # 21: legs separate
    "......DDDOD....DDDOD....",  # 22: lower leg
    ".....DOODDD....DDDDD....",  # 23: sneaker
    "....DDOOOD......DOOOD...",  # 24: sneaker
    "...DDOOOD.......DOOOD...",  # 25: sneaker
    "...DOOOD........DOOOD...",  # 26: sneaker
    "...DOOOD........DOOOD...",  # 27: sneaker
    "...DOOOD.......DOOOOOD..",  # 28: sneaker sole
    "...DOOOOD......DOOOOOOD.",  # 29: sneaker sole
    "...DDDDDD......DDDDDDD..",  # 30: sneaker bottom
    "........................",  # 31
]

# ====== HADRIAN: NARROW COLUMN, slim tailored suit ======
# Everything close to body, narrowest of all four
# Clean minimal outline, gem accent at tie/lapel
# S = dark purple gem accent (tie pin)
HADRIAN_BODY = [
    "........DOOOODDDOD......",  # 6:  narrow shoulders
    "........DDOOOOODDD......",  # 7:  slim suit chest
    ".......DDDOOOOODD.......",  # 8:  suit narrow
    ".......DDDOSOOODD.......",  # 9:  gem tie pin (S)
    ".......DDDDOOODDDDDD....",  # 10: suit body, slim, arm at side
    "........DDDOOOODDDDDD...",  # 11: suit continues narrow
    "........DDDOOODDDODD....",  # 12: suit waist (slim)
    "........DDDOODDDOOD.....",  # 13: suit hip
    ".........DDDDDDDDD......",  # 14: belt (narrow)
    ".........DDOODDOD.......",  # 15: slim trousers
    "........DDDOODDOD.......",  # 16: trousers
    "........DDDOODDDOD......",  # 17: trousers
    ".......DDDOOODDDOOD.....",  # 18: trousers
    ".......DDDOODDDDOODD....",  # 19: trousers
    "......DDDDOODDDDOOODD...",  # 20: trousers
    "......DDDOODD..DDOODD...",  # 21: legs separate
    ".......DDDOD....DDDOD...",  # 22: lower leg
    "......DDDODD....DDODD...",  # 23: dress shoe
    ".....DDDOODD....DDODD...",  # 24: dress shoe (slim, not wide boots)
    ".....DDOOODD....DDODD...",  # 25: dress shoe
    ".....DDOODD.....DDODD...",  # 26: dress shoe
    ".....DDOODD.....DDODD...",  # 27: dress shoe
    ".....DDOODD....DDDODDD..",  # 28: dress shoe sole
    ".....DDOODDD...DDDODDD..",  # 29: dress shoe sole
    ".....DDDDDDD...DDDDDDD..",  # 30: dress shoe bottom
    "........................",  # 31
]

# v9: Percy keeps his own broad torso (rows 6..14) but shares the stride and leg template of the others (rows 15..31)
PERCY_BODY = PERCY_BODY[:9] + ZANDER_BODY[9:]
PERCY_BODY = PERCY_BODY[:8] + [".....DDDOOOODDDDODDD....", ".....DDDOOODDDOOODD....."][0:0] + PERCY_BODY[8:]

CHARACTERS = {
    'percy': {
        # v9: same templates as the others; 5 roles: 1 outline, 2 navy jacket, 3 skin, 4 gold, 5 ginger (hair and beard)
        'colors': {1: (0, 64, 88), 2: (0, 0, 188), 3: (240, 208, 176), 4: (248, 184, 0), 5: (228, 92, 16)},
        'body': PERCY_BODY,
        'head_mods': {(5, 8): 5, (5, 9): 5, (6, 9): 5, (6, 10): 5, (6, 11): 5, (6, 12): 5, (6, 13): 5, (4, 9): 5, (3, 9): 5},
        'head_skin': 3, 'body_accent': 4, 'trident': True,
    },
    'konrad': {
        'colors': {1: (80, 48, 0), 2: (124, 124, 124), 3: (252, 160, 68)},
        'body': KONRAD_BODY,
        'head_mods': {(8, 3): 1, (8, 4): 1, (8, 5): 1, (9, 3): 1, (9, 4): 1, (10, 3): 1},
    },
    'zander': {
        'colors': {1: (0, 64, 88), 2: (60, 188, 252), 3: (164, 228, 252)},
        'body': ZANDER_BODY,
        'head_mods': {(0, 10): 1, (0, 14): 1},
    },
    'hadrian': {
        'colors': {1: (0, 0, 188), 2: (152, 120, 248), 3: (68, 40, 188)},
        'body': HADRIAN_BODY,
        'head_mods': {},
    },
}

def parse_rows(lines):
    rows = []
    for line in lines:
        row = []
        for ch in line:
            if ch == '.': row.append(0)
            elif ch == 'D': row.append(1)
            elif ch == 'O': row.append(2)
            elif ch == 'S': row.append(3)
        while len(row) < 24:
            row.append(0)
        row = row[:24]
        rows.append(row)
    return rows

def build_grid(body_rows, head_mods, info=None):
    info = info or {}
    head = parse_rows(HEAD)
    body = parse_rows(body_rows)
    if 'head_skin' in info:
        head = [[info['head_skin'] if v == 3 else (info['head_hair'] if (v == 1 and 'head_hair' in info) else v) for v in r] for r in head]
    if 'body_accent' in info:
        body = [[info['body_accent'] if v == 3 else v for v in r] for r in body]
    grid = head + body
    assert len(grid) == 32, f"Expected 32 rows, got {len(grid)}"
    for (y, x), v in head_mods.items():
        if 0 <= y < 32 and 0 <= x < 24 and grid[y][x] == 0:
            grid[y][x] = v
    return grid

def measure_widths(grid):
    """Measure the width of non-transparent pixels at each row."""
    widths = []
    for y in range(32):
        pixels = [x for x in range(24) if grid[y][x] > 0]
        if pixels:
            widths.append(max(pixels) - min(pixels) + 1)
        else:
            widths.append(0)
    return widths

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art" / "_v6_out" / "cv9"


def add_trident(grid):
    """Percy only: gold trident held at the front hand (same side the others extend their arm), planted."""
    g = [row[:] for row in grid]
    for y in range(5, 8):
        for x in (18, 20, 22):
            g[y][x] = 4
    for x in range(18, 23):
        g[8][x] = 4
    for y in range(9, 32):
        g[y][20] = 4
    # hand over the shaft at the arm row of the template (rows 9..10)
    for y in (10, 11):
        for x in (18, 19):
            g[y][x] = 3
    return g


def make_strip(grid, colors):
    offsets = [0, 0, -1, -1, 0, 0, 1]
    strip = Image.new('RGBA', (168, 32), (0, 0, 0, 0))
    for fi, yo in enumerate(offsets):
        xs = fi * 24
        for y in range(32):
            sy = y - yo
            for x in range(24):
                if 0 <= sy < 32:
                    v = grid[sy][x]
                    if v > 0:
                        strip.putpixel((xs + x, y), (*colors[v], 255))
    return strip


def enforce_tiles(strip):
    import numpy as np
    a = np.array(strip)
    for f in range(7):
        for ty in range(0, 32, 8):
            for tx in range(0, 24, 8):
                while True:
                    t = a[ty:ty + 8, f * 24 + tx:f * 24 + tx + 8]
                    cnt = {}
                    for y in range(8):
                        for x in range(8):
                            if t[y, x, 3]:
                                k = tuple(int(v) for v in t[y, x, :3]); cnt[k] = cnt.get(k, 0) + 1
                    if len(cnt) <= 3:
                        break
                    least = min(cnt, key=cnt.get)
                    near = min((c for c in cnt if c != least), key=lambda c: sum((p - q) ** 2 for p, q in zip(c, least)))
                    for y in range(8):
                        for x in range(8):
                            if t[y, x, 3] and tuple(int(v) for v in t[y, x, :3]) == least:
                                t[y, x, :3] = near
    return Image.fromarray(a, "RGBA")


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    OUT.mkdir(parents=True, exist_ok=True)
    for name, info in CHARACTERS.items():
        if only and name != only:
            continue
        grid = build_grid(info['body'], info['head_mods'], info)
        if info.get('trident'):
            grid = add_trident(grid)
        for i, row in enumerate(grid):
            assert len(row) == 24, f"{name} row {i}: len={len(row)}, expected 24"
        strip = enforce_tiles(make_strip(grid, info['colors']))
        strip.save(OUT / f"{name}_battle.png")
        strip.resize((168 * 6, 32 * 6), Image.NEAREST).save(OUT / f"{name}_battle_6x.png")
        print("wrote", OUT / f"{name}_battle.png")


if __name__ == '__main__':
    main()
