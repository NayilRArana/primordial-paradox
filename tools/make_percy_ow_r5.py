"""Build percy_ow_r3.png (128x24, 8 frames of 16x24) in the same chibi style as zander_ow_v2: big head, one black outline,
flat fills, no shading steps, a 2 row legs-and-boots block. Four colours (black, navy, brown hair beard belt boots and a wooden trident, skin), at most three per 8x8 tile. Frame order: down idle, down walk, up idle, up walk, right idle, right walk, left idle,
left walk. Run from the repo root: python tools/make_percy_ow_r5.py
"""
from PIL import Image
ROOT = "game/"
C = {"#": (0,0,0), "n": (0,64,88), "w": (252,252,252), "h": (80,48,0), "b": (80,48,0), "s": (240,208,176)}

def head(kind):
    if kind == "down":
        inner = ["hhhhhhhh", "hssssssh", "ss#ss#ss", "ssssssss", "bbbbbbbb", "bbbbbbbb"]
    elif kind == "up":
        inner = ["hhhhhhhh"] * 6
    else:  # right profile
        inner = ["hhhhhhhh", "hhhhhhss", "hhhhs#ss", "hhhhssss", "hhhhbbbb", "hhhhbbbb"]
    rows = [(3, "########")]
    for r in inner: rows.append((2, "#" + r + "#"))
    rows.append((3, "########"))
    return rows

def body(kind):
    # Per 8x8 tile the sheet allows three colours: the head tiles hold black, brown, skin; the body tiles black, navy, brown.
    rows = [(1, "#nnnnnnnnnn#")]
    for _ in range(4): rows.append((1, "#nnnnnnnnnn#"))
    rows.append((1, "#hhhhhhhhhh#"))
    rows.append((2, "#nnnnnnnn#"))
    for _ in range(3): rows.append((3, "#nn##nn#"))
    rows.append((3, "#hh##hh#"))
    rows.append((2, "##########"))
    return rows

def build(kind, lift):
    f = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    y = 3 - lift
    for off, s in head(kind) + body(kind):
        for i, ch in enumerate(s):
            if ch != ".": f.putpixel((off + i, y), C[ch] + (255,))
        y += 1
    # trident: pole at x13, prongs x12 and x14 on the top rows
    g = C["h"] + (255,)
    top = 3 - lift
    for yy in range(top + 1, y - 1): f.putpixel((13, yy), g)
    for yy in (top, top + 1):
        f.putpixel((12, yy), g); f.putpixel((14, yy), g)
    f.putpixel((13, top), g)
    return f

frames = [build("down", 0), build("down", 1), build("up", 0), build("up", 1)]
ri, rw = build("right", 0), build("right", 1)
frames += [ri, rw, ri.transpose(Image.Transpose.FLIP_LEFT_RIGHT), rw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)]
sheet = Image.new("RGBA", (128, 24), (0, 0, 0, 0))
for i, f in enumerate(frames): sheet.alpha_composite(f, (i * 16, 0))
for p in ("sprites_src/chars/percy_ow_r3.png", "datafiles/art/percy_ow_r3.png"): sheet.save(ROOT + p)
print("ok", [f.getchannel("A").getbbox() for f in frames[:2]])
