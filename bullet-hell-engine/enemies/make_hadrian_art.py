"""Draw Hadrian and his bullets into enemies/art/ with Pillow.

Deviation bracket: REBUILD 1.9b gives sizes, frames, joints and colours but
not the original pixels, so the figures here are drawn from those words.
What follows the spec: colours are NES 2C02 values checked against
data/nes_palette.json; heads, hands, shoes, helms and bullets are letter
grids; the suit is tapered tubes through shoulder, elbow, wrist, hip, knee
and ankle, drawn 8 times larger and brought down by majority (black cloth,
navy towards the light, violet on the edge); hadrian_big is 64 by 80 with
two breaths and a hit frame, bident in hand and helm under the arm;
spr_pp_hadrian_edge has stand twice, ready, leap, strike and cast with the
helm on, and its json holds foot and each pose's hand; spr_pp_hadrian_vanish
has three frames by a 4 by 4 ordered pattern, fewer pixels and colder each
time; spr_pp_bul_bident_dir is 16 px with eight frames clockwise from right;
spr_pp_bul_packet and spr_pp_bul_cable are 8 px; spr_pp_bul_shade is 16 px;
spr_pp_fx_glint is 8 px with three thin frames.

Run as a script it writes beside itself, so a copied tree rebuilds the same
files byte for byte.
"""

import json
import math
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / "art"
SCALE = 8

# NES 2C02 colours (data/nes_palette.json entries).
C = {
    ".": (0, 0, 0, 0),
    "K": (0, 0, 0, 255),        # $0F
    "N": (0, 0, 188, 255),      # $02 navy
    "n": (0, 120, 248, 255),    # $11 light navy
    "V": (104, 68, 252, 255),   # $13 violet
    "v": (152, 120, 248, 255),  # $23 light violet
    "W": (248, 248, 248, 255),  # $31
    "g": (188, 188, 188, 255),  # $16
    "G": (124, 124, 124, 255),  # $00
    "S": (240, 208, 176, 255),  # $36 skin
    "B": (172, 124, 0, 255),    # $18 bronze
    "Y": (248, 184, 0, 255),    # $28 gold
    "C": (0, 232, 216, 255),    # $2A cold cyan
}
GLINT = None  # built below from the thin star frames


def grid(rows, xy, img):
    """Paste a letter grid at xy on img."""
    d = ImageDraw.Draw(img)
    x0, y0 = xy
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                d.point((x0 + i, y0 + j), fill=C[ch])


HEAD = [
    "...KKKKKKKK...",
    "..KNNNNNNNNK..",
    ".KNvvvvvvvvNK.",
    ".KNvSSSSSSvNK.",
    ".KNSSSSSSSSNK.",
    ".KNSKSSKSNSK.",
    ".KNSSSSSSSSNK.",
    ".KNSSSKSSSSNK.",
    "..KNSSSSSKNK..",
    "...KvvvvK....",
]
HELM = [
    "....BBBB....",
    "..BBYBBYBB..",
    ".BKKKKKKKKB.",
    ".BVvvvvvvvVB.",
    ".BVNKKKKNVB.",
    ".BVNNNNNNVB.",
    "..BNNNNNB...",
    "...B...B....",
]
HAND = [
    ".SSSS.",
    "SSSSSS",
    "SKSSKS",
    "SSSSSS",
    ".SggS.",
]
SHOE = [
    "KKKKKK..",
    "KNVKKKK.",
    "KKKKKKKK",
]
PACKET = [
    ".KKKKKK.",
    "KWWWWWWK",
    "KWnKKnWK",
    "KWKKKKWK",
    "KWWWWWWK",
    ".KKKKKK.",
]
CABLE = [
    "KK....K.",
    "K.K..K.K",
    ".K.KK...",
    "..KK....",
    ".K.KK...",
    "K.K..K.K",
]
SHADE = [
    ".....KKKK.....",
    "...KKvvvvKK...",
    "..KvvKKKKvvK..",
    "..KvKCCCCKvK..",
    "..KvvKKKKvvK..",
    "..KvvvvvvvvK..",
    ".KvvvKvvKvvvK.",
    ".KvKvvvvvvKvK.",
    ".KvvvvvvvvvvK.",
    ".KvvvvvvvvvvK.",
    "..KvvKvvKvvK..",
    "..KK.KKKK.KK..",
]


def sheet(frames, w, h):
    img = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        img.paste(fr, (i * w, 0))
    return img


def save(img, name, meta):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{name}.png")
    (OUT / f"{name}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def down_majority(big, w, h):
    """Bring an 8 times larger drawing down by majority colour in each block."""
    src = big.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            votes = Counter()
            for yy in range(y * SCALE, (y + 1) * SCALE):
                for xx in range(x * SCALE, (x + 1) * SCALE):
                    votes[src[xx, yy]] += 1
            dst[x, y] = votes.most_common(1)[0][0]
    return out


def tube(d, a, b, width):
    d.line([a[0] * SCALE, a[1] * SCALE, b[0] * SCALE, b[1] * SCALE], fill=C["K"], width=width * SCALE)
    d.line([(a[0] - 1) * SCALE, (a[1] + 1) * SCALE, (b[0] - 1) * SCALE, (b[1] + 1) * SCALE],
           fill=C["N"], width=max(1, (width - 2)) * SCALE)
    d.line([(a[0] + width // 2) * SCALE, (a[1] - width // 2) * SCALE,
            (b[0] + width // 2) * SCALE, (b[1] - width // 2) * SCALE],
           fill=C["V"], width=SCALE)


def suit(pose):
    """Tapered suit tubes through the pose joints, drawn large and brought down."""
    big = Image.new("RGBA", (64 * SCALE, 80 * SCALE), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    # Torso: shoulder to hip for each side, then limbs shoulder-elbow-wrist and hip-knee-ankle.
    for side in ("L", "R"):
        tube(d, pose[f"sh{side}"], pose[f"hip{side}"], 5)
        tube(d, pose[f"sh{side}"], pose[f"el{side}"], 4)
        tube(d, pose[f"el{side}"], pose[f"wr{side}"], 3)
        tube(d, pose[f"hip{side}"], pose[f"kn{side}"], 4)
        tube(d, pose[f"kn{side}"], pose[f"an{side}"], 3)
        for joint, r in ((f"sh{side}", 3), (f"el{side}", 2), (f"hip{side}", 3), (f"kn{side}", 2)):
            x, y = pose[joint]
            d.ellipse([(x - r) * SCALE, (y - r) * SCALE, (x + r) * SCALE, (y + r) * SCALE], fill=C["K"])
    tube(d, pose["shL"], pose["shR"], 5)
    tube(d, pose["hipL"], pose["hipR"], 5)
    return down_majority(big, 64, 80)


def figure(pose, helm_on=False, helm_under_arm=False, bident=False):
    img = suit(pose)
    d = ImageDraw.Draw(img)
    hx, hy = pose["head"]
    if helm_on:
        grid(HELM, (hx - 6, hy - 2), img)
        grid(HEAD[4:], (hx - 7, hy + 6), img)
    else:
        grid(HEAD, (hx - 7, hy), img)
    for side in ("L", "R"):
        wx, wy = pose[f"wr{side}"]
        grid(HAND, (wx - 3, wy - 2), img)
        ax, ay = pose[f"an{side}"]
        grid(SHOE, (ax - 4, ay - 1), img)
    if helm_under_arm:
        wx, wy = pose["wrL"]
        grid(HELM, (wx - 6, wy + 2), img)
    if bident:
        x, y = pose["wrR"]
        d.line([(x, y + 4), (x + 10, y - 18)], fill=C["g"], width=2)
        d.line([(x + 10, y - 18), (x + 8, y - 24)], fill=C["W"], width=1)
        d.line([(x + 10, y - 18), (x + 13, y - 23)], fill=C["W"], width=1)
        d.line([(x + 10, y - 18), (x + 11, y - 25)], fill=C["W"], width=1)
    return img


def pose(head, sh_y, **over):
    base = {
        "head": head,
        "shL": (26, sh_y), "elL": (20, sh_y + 14), "wrL": (18, sh_y + 26),
        "shR": (38, sh_y), "elR": (44, sh_y + 14), "wrR": (46, sh_y + 26),
        "hipL": (27, sh_y + 24), "knL": (25, sh_y + 38), "anL": (24, 76),
        "hipR": (37, sh_y + 24), "knR": (39, sh_y + 38), "anR": (40, 76),
    }
    base.update(over)
    return base


POSES = {
    "stand0": pose((32, 4), 24),
    "stand1": pose((32, 5), 25),
    "ready": pose((32, 8), 28, elL=(16, 44), wrL=(22, 52), elR=(48, 44), wrR=(42, 52),
                  knL=(18, 58), anL=(16, 74), knR=(46, 58), anR=(48, 74)),
    "leap": pose((32, 2), 22, elL=(14, 30), wrL=(10, 18), elR=(50, 30), wrR=(54, 18),
                 knL=(18, 44), anL=(12, 58), knR=(46, 44), anR=(52, 58)),
    "strike": pose((32, 4), 24, elR=(52, 30), wrR=(60, 28), elL=(16, 40), wrL=(20, 50)),
    "cast": pose((32, 4), 24, elR=(48, 20), wrR=(52, 8), elL=(18, 38), wrL=(22, 48)),
}


def vanish_frames(base):
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    cold = {C["K"]: C["N"], C["N"]: C["V"], C["V"]: C["v"], C["S"]: C["g"], C["W"]: C["C"], C["g"]: C["v"]}
    frames = []
    for keep, colder in ((12, False), (8, True), (4, True)):
        img = Image.new("RGBA", base.size, (0, 0, 0, 0))
        src, dst = base.load(), img.load()
        w, h = base.size
        for y in range(h):
            for x in range(w):
                if src[x, y][3] and bayer[y % 4][x % 4] < keep:
                    px = src[x, y]
                    dst[x, y] = cold.get(px, px) if colder else px
        frames.append(img)
    return frames


def bident_dir(angle_deg):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    tip = (8 + 7 * ux, 8 + 7 * uy)
    butt = (8 - 5 * ux, 8 - 5 * uy)
    d.line([butt, tip], fill=C["g"], width=2)
    for off in (-2, 0, 2):
        p0 = (tip[0] + px * off - ux * 1, tip[1] + py * off - uy * 1)
        p1 = (tip[0] + px * off + ux * 2, tip[1] + py * off + uy * 2)
        d.line([p0, p1], fill=C["W"], width=1)
    d.point((6, 6), fill=C["Y"])
    return img


def packet(second=False):
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    grid(PACKET, (0, 1), img)
    if second:
        grid(CABLE, (0, 0), img)
    return img


def cable(second=False):
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    grid(CABLE, (0, 1), img)
    if second:
        d = ImageDraw.Draw(img)
        d.point((3, 3), fill=C["Y"]); d.point((4, 4), fill=C["Y"])
    return img


def shade(second=False):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    grid(SHADE, (0, 2), img)
    if second:
        d = ImageDraw.Draw(img)
        d.point((7, 12), fill=C["C"]); d.point((8, 13), fill=C["C"]); d.point((9, 12), fill=C["C"])
    return img


def glint(frame):
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = (1, 3, 2)[frame]
    d.line([(4 - r, 4), (4 + r, 4)], fill=C["W"], width=1)
    d.line([(4, 4 - r), (4, 4 + r)], fill=C["W"], width=1)
    d.line([(4 - r // 2, 4 - r // 2), (4 + r // 2, 4 + r // 2)], fill=C["C"], width=1)
    d.point((4, 4), fill=C["Y"])
    return img


def bullet_meta(name, w, frames):
    return {"name": name, "file": f"{name}.png", "fps": 5.0, "frame_w": w, "frame_h": w, "frames": frames,
            "format": 1, "kind": "dodge_sprite", "title": name, "transparent": True}


def main():
    big_frames = [figure(POSES["stand0"], helm_under_arm=True, bident=True),
                  figure(POSES["stand1"], helm_under_arm=True, bident=True),
                  figure(POSES["stand0"], helm_under_arm=True, bident=True)]
    # Hit frame: the stand pose shifted and flashed pale at the head.
    hit = big_frames[2].copy()
    d = ImageDraw.Draw(hit)
    d.rectangle([24, 4, 40, 13], fill=C["v"])
    big_frames[2] = hit
    save(sheet(big_frames, 64, 80), "hadrian_big", {
        "name": "hadrian_big", "file": "hadrian_big.png", "fps": 2.0, "frame_w": 64, "frame_h": 80,
        "frames": 3, "format": 1, "kind": "enemy_big", "anchor": "bottom_centre",
        "frame_names": ["idle0", "idle1", "hit"], "hit_frame": 2, "sprite": "hadrian", "transparent": True,
        "note": "Hadrian battle sheet: dark tapered suit, bident in hand and helm under the arm, two breaths and a hit frame."})

    order = ["stand0", "stand1", "ready", "leap", "strike", "cast"]
    edge_frames = []
    for name in order:
        edge_frames.append(figure(POSES[name], helm_on=(name == "cast")))
    save(sheet(edge_frames, 64, 80), "spr_pp_hadrian_edge", {
        "name": "spr_pp_hadrian_edge", "file": "spr_pp_hadrian_edge.png", "fps": 5.0, "frame_w": 64, "frame_h": 80,
        "frames": len(order), "format": 1, "kind": "actor", "anchor": "bottom_centre",
        "frame_names": order, "hit_frame": 4, "sprite": "hadrian", "transparent": True, "foot": [32, 78],
        "poses": [{"name": n, "hand": list(POSES[n]["wrR"])} for n in order],
        "note": "Actor sheet with no bident: stand twice, ready, leap, strike and cast with the helm on. Foot and each pose's hand are from the feet when facing right."})

    save(sheet(vanish_frames(edge_frames[0]), 64, 80), "spr_pp_hadrian_vanish", {
        "name": "spr_pp_hadrian_vanish", "file": "spr_pp_hadrian_vanish.png", "fps": 5.0, "frame_w": 64, "frame_h": 80,
        "frames": 3, "format": 1, "kind": "actor", "anchor": "bottom_centre",
        "frame_names": ["vanish0", "vanish1", "vanish2"], "hit_frame": 0, "sprite": "hadrian", "transparent": True,
        "foot": [32, 78], "poses": [{"name": "vanish0", "hand": list(POSES["stand0"]["wrR"])}],
        "note": "Three vanish frames by a 4 by 4 ordered pattern: fewer pixels and colder each time."})

    dirs = sheet([bident_dir(a) for a in range(0, 360, 45)], 16, 16)
    save(dirs, "spr_pp_bul_bident_dir", bullet_meta("spr_pp_bul_bident_dir", 16, 8))
    save(sheet([packet(False), packet(True)], 8, 8), "spr_pp_bul_packet", bullet_meta("spr_pp_bul_packet", 8, 2))
    save(sheet([cable(False), cable(True)], 8, 8), "spr_pp_bul_cable", bullet_meta("spr_pp_bul_cable", 8, 2))
    save(sheet([shade(False), shade(True)], 16, 16), "spr_pp_bul_shade", bullet_meta("spr_pp_bul_shade", 16, 2))
    save(sheet([glint(i) for i in range(3)], 8, 8), "spr_pp_fx_glint", bullet_meta("spr_pp_fx_glint", 8, 3))


if __name__ == "__main__":
    main()
