"""Draw the Last Ferryman and his bullets into enemies/art/ with Pillow.

Deviation bracket: the words in REBUILD 1.9b give sizes, frames and features
but not the original pixels, so the shapes here are drawn from those words
rather than copied. Sizes, frame counts, frame order, features and the nine
NES colours follow the spec: last_ferryman_big (64 by 80, two breaths and a
hit frame), last_ferryman_haunt (the same without the boathook, twice solid
and twice faint, striking with the arm straight out), and the 16 px corpse
lamp, the 8 px marsh light and the 16 px obol, two frames each, with faint
variants that keep every other pixel.

Run as a script it writes beside itself, so a copied tree rebuilds the same
files byte for byte.
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / "art"

# Nine NES colours including transparency (2C02 entries in brackets).
C = {
    ".": (0, 0, 0, 0),
    "K": (0, 0, 0, 255),        # $0F black
    "W": (248, 248, 248, 255),  # $31 white
    "g": (188, 188, 188, 255),  # $16 light grey
    "S": (240, 208, 176, 255),  # $36 pale skin
    "T": (0, 64, 88, 255),      # $0C dark teal
    "t": (0, 136, 136, 255),    # $1C teal
    "C": (0, 232, 216, 255),    # $2A cyan light
    "Y": (248, 216, 120, 255),  # $38 yellow lamp light
}
PALETTE_ENTRIES = [15, 49, 22, 54, 12, 28, 42, 56]


def sheet(frames, w, h):
    img = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        img.paste(fr, (i * w, 0))
    return img


def save(img, name, meta):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{name}.png")
    (OUT / f"{name}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def faint_of(img):
    """Every other pixel gone: a checkerboard mask over non transparent pixels."""
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    src, dst = img.load(), out.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if (x + y) % 2 == 0:
                dst[x, y] = src[x, y]
    return out


def ferryman(breath=0, strike=False, boathook=True, hit=False):
    """One 64 by 80 frame: conductor cap, pale face, white beard, teal oilskin ending in rags."""
    img = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bob = breath  # second breath sits one pixel lower
    dx = 2 if hit else 0
    # Ticket machine, grey box at his right side with a slot and a ticket.
    d.rectangle([44 + dx, 38 + bob, 57 + dx, 54 + bob], fill=C["g"], outline=C["K"])
    d.rectangle([48 + dx, 42 + bob, 54 + dx, 44 + bob], fill=C["K"])
    d.rectangle([49 + dx, 44 + bob, 53 + dx, 50 + bob], fill=C["Y"])
    # Oilskin body, widening to the shoulders and ending in rags.
    body = [(21 + dx, 36 + bob), (43 + dx, 36 + bob), (45 + dx, 58 + bob), (40 + dx, 66 + bob),
            (37 + dx, 60 + bob), (34 + dx, 67 + bob), (30 + dx, 61 + bob), (27 + dx, 68 + bob),
            (23 + dx, 61 + bob), (19 + dx, 59 + bob)]
    d.polygon(body, fill=C["t"], outline=C["K"])
    d.polygon([(26 + dx, 36 + bob), (33 + dx, 36 + bob), (32 + dx, 58 + bob), (27 + dx, 58 + bob)], fill=C["T"])
    d.line([(32 + dx, 40 + bob), (32 + dx, 58 + bob)], fill=C["K"], width=1)
    for y in (42, 48, 54):
        d.point((28 + dx, y + bob), fill=C["Y"]); d.point((36 + dx, y + bob), fill=C["Y"])
    # Beard, white and jagged, over the chest top.
    d.polygon([(26 + dx, 24 + bob), (38 + dx, 24 + bob), (36 + dx, 36 + bob), (33 + dx, 31 + bob),
               (32 + dx, 38 + bob), (29 + dx, 31 + bob), (28 + dx, 36 + bob)], fill=C["W"], outline=C["K"])
    # Pale face with a light in each eye socket.
    d.rectangle([26 + dx, 14 + bob, 38 + dx, 27 + bob], fill=C["S"], outline=C["K"])
    eye = C["W"] if hit else C["Y"]
    for ex in (29, 34):
        d.rectangle([ex + dx, 19 + bob, ex + 1 + dx, 21 + bob], fill=eye)
        d.point((ex + dx, 22 + bob), fill=C["K"])
    d.line([(30 + dx, 25 + bob), (34 + dx, 25 + bob)], fill=C["K"])
    # Conductor cap with a black peak.
    d.rectangle([24 + dx, 8 + bob, 40 + dx, 15 + bob], fill=C["T"], outline=C["K"])
    d.rectangle([24 + dx, 13 + bob, 40 + dx, 15 + bob], fill=C["K"])
    d.rectangle([38 + dx, 14 + bob, 46 + dx, 16 + bob], fill=C["K"])
    d.point((32 + dx, 10 + bob), fill=C["Y"])
    # Hurricane lamp in the left hand.
    lx, ly = 10 + dx, 40 + bob
    d.line([(21 + dx, 40 + bob), (lx + 5, ly + 2)], fill=C["t"], width=3)
    d.rectangle([lx, ly, lx + 9, ly + 3], fill=C["K"])
    d.rectangle([lx + 1, ly + 3, lx + 8, ly + 11], fill=C["Y"], outline=C["K"])
    d.rectangle([lx + 3, ly + 5, lx + 6, ly + 9], fill=C["W"])
    d.rectangle([lx, ly + 11, lx + 9, ly + 13], fill=C["K"])
    d.line([(lx + 2, ly), (lx + 4, ly - 3), (lx + 6, ly)], fill=C["K"], width=1)
    # Right arm: straight out when striking.
    if strike:
        d.rectangle([40 + dx, 38 + bob, 58 + dx, 42 + bob], fill=C["t"], outline=C["K"])
        d.rectangle([58 + dx, 37 + bob, 62 + dx, 43 + bob], fill=C["S"], outline=C["K"])
    else:
        d.line([(43 + dx, 42 + bob), (48 + dx, 52 + bob)], fill=C["t"], width=4)
        d.rectangle([47 + dx, 51 + bob, 52 + dx, 56 + bob], fill=C["S"], outline=C["K"])
    # Boathook: long pole from the right hand, spike and bent hook at the tip.
    if boathook and not strike:
        d.line([(50 + dx, 53 + bob), (61 + dx, 22 + bob)], fill=C["g"], width=2)
        d.line([(61 + dx, 22 + bob), (62 + dx, 16 + bob)], fill=C["W"], width=2)
        d.line([(62 + dx, 16 + bob), (58 + dx, 14 + bob), (57 + dx, 18 + bob)], fill=C["W"], width=2)
    return img


def corpse_lamp(second=False):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([(5, 2), (8, 0), (11, 2)], fill=C["K"], width=1)
    d.rectangle([3, 2, 12, 4], fill=C["K"])
    d.rectangle([3, 4, 12, 12], fill=C["Y"], outline=C["K"])
    top = 4 if second else 5
    d.rectangle([5, top, 10, 11], fill=C["W"])
    for ex in (6, 9):  # a face in the lamp glass
        d.point((ex, 7), fill=C["K"]); d.point((ex, 8), fill=C["K"])
    d.line([(6, 10), (9, 10)], fill=C["K"])
    d.rectangle([2, 12, 13, 14], fill=C["K"])
    d.rectangle([2, 14, 13, 15], fill=C["g"])
    return img


def marsh_light(second=False):
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(4, 0), (6, 3), (6, 6), (4, 7), (2, 6), (2, 3)] if second else [(4, 1), (6, 3), (6, 6), (4, 7), (2, 6), (2, 3)]
    d.polygon(pts, fill=C["t"], outline=C["K"])
    d.polygon([(4, 3 if second else 4), (5, 5), (4, 6), (3, 5)], fill=C["Y"])
    d.point((4, 5), fill=C["W"])
    return img


def obol(second=False):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Owl standing in the boat: ear tufts, ringed eyes, one wing raised in frame two.
    d.line([(5, 3), (4, 1)], fill=C["K"], width=1); d.line([(10, 3), (11, 1)], fill=C["K"], width=1)
    d.ellipse([4, 2, 11, 9], fill=C["g"], outline=C["K"])
    for ex in (6, 9):
        d.point((ex, 5), fill=C["Y"]); d.point((ex, 6), fill=C["K"])
    d.point((7, 7), fill=C["Y"])
    wing = [(4, 6), (2, 4 if second else 7), (4, 9)] if second else [(4, 6), (3, 8), (4, 9)]
    d.polygon(wing, fill=C["T"], outline=C["K"])
    d.polygon([(11, 6), (13, 7), (11, 9)], fill=C["T"], outline=C["K"])
    # Boat hull under the owl, with a mast stub and a pale sail tick.
    d.polygon([(2, 11), (13, 11), (11, 14), (4, 14)], fill=C["T"], outline=C["K"])
    d.line([(7, 11), (7, 9)], fill=C["K"])
    d.polygon([(7, 9), (10, 10), (7, 11)], fill=C["W"])
    d.line([(3, 15), (6, 15)], fill=C["C"]); d.line([(9, 15), (12, 15)], fill=C["C"])
    return img


def bullet_meta(name, w, frames):
    return {"name": name, "file": f"{name}.png", "fps": 5.0, "frame_w": w, "frame_h": w, "frames": frames,
            "format": 1, "kind": "dodge_sprite", "title": name, "transparent": True, "colour_count": 9}


def main():
    big = sheet([ferryman(0), ferryman(1), ferryman(0, hit=True)], 64, 80)
    save(big, "last_ferryman_big", {
        "name": "last_ferryman_big", "file": "last_ferryman_big.png", "fps": 2.0, "frame_w": 64, "frame_h": 80,
        "frames": 3, "format": 1, "kind": "enemy_big", "anchor": "bottom_centre",
        "frame_names": ["idle0", "idle1", "hit"], "hit_frame": 2, "palette_entries": PALETTE_ENTRIES,
        "sprite": "last_ferryman", "transparent": True,
        "note": "Last Ferryman battle sheet: conductor cap, pale face with a light in each socket, white beard, teal oilskin ending in rags, ticket machine, hurricane lamp and boathook."})

    sold = ferryman(0, strike=False, boathook=False)
    strike = ferryman(0, strike=True, boathook=False)
    haunt = sheet([sold, strike, faint_of(sold), faint_of(strike)], 64, 80)
    save(haunt, "last_ferryman_haunt", {
        "name": "last_ferryman_haunt", "file": "last_ferryman_haunt.png", "fps": 2.0, "frame_w": 64, "frame_h": 80,
        "frames": 4, "format": 1, "kind": "actor", "anchor": "bottom_centre",
        "frame_names": ["idle", "strike", "idle_faint", "strike_faint"], "palette_entries": PALETTE_ENTRIES,
        "sprite": "last_ferryman", "transparent": True, "foot": [32, 74],
        "poses": [{"name": "idle", "hand": [50, 53]}, {"name": "strike", "hand": [60, 40]},
                  {"name": "idle_faint", "hand": [50, 53]}, {"name": "strike_faint", "hand": [60, 40]}],
        "note": "Actor sheet without the boathook: twice solid and twice faint, striking with the arm straight out. Hand is from the feet when facing right."})

    for name, maker, size in (("spr_pp_bul_corpse_lamp", corpse_lamp, 16),
                              ("spr_pp_bul_marsh_light", marsh_light, 8),
                              ("spr_pp_bul_obol", obol, 16)):
        solid = sheet([maker(False), maker(True)], size, size)
        save(solid, name, bullet_meta(name, size, 2))
        save(faint_of(solid), name + "_faint", bullet_meta(name + "_faint", size, 2))


if __name__ == "__main__":
    main()
