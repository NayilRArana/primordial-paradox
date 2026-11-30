"""Uriel (Urien in the dialogue): the elderly neighbour of the halls car park. Overworld walking sheet, 8 frames of
16 x 16, the order every other overworld sheet uses (down 0/1, up 0/1, right 0/1, left 0/1), at 6 fps.

Hand authored rather than put through the parametric cast: he is a different build (stooped, short, a walking stick
in his left hand, thin grey hair, glasses, a pale cardigan, grey trousers) and the parametric body is one upright
figure. The same rules hold: three entries only (ink, white, grey; the {$0F, $30, $00} triple Hadrian's sheet already
spends, so it is legal on every ground the cast is), at most three codes in any 8 x 8 tile, one ink outline pass.

Codes: k ink, s white (face, hands, cardigan), a grey (hair, trousers). No other code is allowed.

Usage:  python art/make_uriel_ow.py          writes game/sprites_src/chars/uriel_ow_v2.png and .json
        python art/make_uriel_ow.py --dump   prints the frames as text
        python art/make_uriel_ow.py --sheet PATH  also writes a labelled contact sheet at 6x
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from PIL import Image  # noqa: E402
from make_characters import Grid  # noqa: E402
import make_characters_v2 as v2  # noqa: E402

PALETTE = {"k": v2.INK, "s": v2.WHITE, "a": v2.GREY}

# Head and neck (rows 1 to 7), the same for stand and walk. The head sits one row lower than the others', which with the
# shoulders drawn narrower is the stoop. The cardigan is rows 8 to 12.
HEAD_DOWN = [
    "................",
    "......aaaa......",
    ".....aaaaaa.....",
    ".....assssa.....",
    ".....skssks.....",   # the glasses read as two ink eyes in a pale face
    ".....ssssss.....",
    "......ssss......",
    ".......ss.......",
]
BODY_DOWN = [
    "....ssssssss....",
    "...ssssssssss...",
    "...sssssassss...",   # one button line down the cardigan front
    "...sssssassss...",
    "....sssasss.....",
]
LEGS_DOWN_STAND = [
    ".....aa..aa.....",
    ".....aa..aa.....",
    "....aaa..aaa....",
]
LEGS_DOWN_WALK = [
    ".....aa..aa.....",
    "....aa....aa....",
    "...aaa....aaa...",
]
HEAD_UP = [
    "................",
    "......aaaa......",
    ".....aaaaaa.....",
    ".....aaaaaa.....",
    ".....aaaaaa.....",
    ".....aaaaaa.....",
    "......aaaa......",
    ".......ss.......",
]
BODY_UP = [
    "....ssssssss....",
    "...ssssssssss...",
    "...ssssssssss...",
    "...sssssssss....",
    "....ssssssss....",
]
HEAD_RIGHT = [
    "................",
    ".....aaaa.......",
    "....aaaaaa......",
    "....aaasss......",
    "....aaakss......",   # glasses lens at the eye, nose at the leading edge
    ".....aasss......",
    "......sss.......",
    "......ss........",
]
BODY_RIGHT = [
    "...ssssss.......",   # the back rounds out behind the head: the stoop in profile
    "..ssssssss......",
    "..sssssssss.....",
    "..ssssssas......",
    "...ssssss.......",
]
LEGS_RIGHT_STAND = [
    ".....aa.aa......",
    ".....aa.aa......",
    "....aaa.aaa.....",
]
LEGS_RIGHT_WALK = [
    "......aaaa......",
    ".....aa..aa.....",
    "....aaa..aaa....",
]


def build_frame(view, walk):
    head, body, legs = {
        "down": (HEAD_DOWN, BODY_DOWN, LEGS_DOWN_WALK if walk else LEGS_DOWN_STAND),
        "up": (HEAD_UP, BODY_UP, LEGS_DOWN_WALK if walk else LEGS_DOWN_STAND),
        "right": (HEAD_RIGHT, BODY_RIGHT, LEGS_RIGHT_WALK if walk else LEGS_RIGHT_STAND),
    }[view]
    grid = Grid(16, 16)
    for y, row in enumerate(list(head) + list(body) + list(legs)):
        grid.text(y, row)
    grid.outline("k")
    # The stick, in his left hand (the right of the picture when he faces us, the leading side in profile). Drawn
    # after the outline so it stays one ink pixel wide with a clear column between it and the cardigan; it is planted
    # one column further on the walking frame, and has a crook at the top.
    shaft_x = {"down": 14, "up": 14, "right": 12}[view] + (1 if (walk and view == "right") else 0)
    for y in range(11, 15):
        grid.put(shaft_x, y, "k")
    grid.put(shaft_x - 1, 10, "k")
    grid.put(shaft_x, 10, "k")
    return grid


def frames():
    out = []
    for view in ("down", "up", "right"):
        for walk in (False, True):
            out.append(build_frame(view, walk))
    out.append(out[4].mirrored())
    out.append(out[5].mirrored())
    return out


def audit(fs):
    worst = 0
    for grid in fs:
        count, _at, _codes = v2.tile_audit(grid)
        worst = max(worst, count)
    return worst


def main():
    fs = frames()
    if "--dump" in sys.argv:
        for i, g in enumerate(fs):
            print("frame", i)
            print("\n".join(g.dump()))
        return 0
    worst = audit(fs)
    if worst > 3:
        raise SystemExit("an 8x8 tile carries %d codes; a sprite tile holds 3" % worst)
    sheet = v2.image_of(fs, PALETTE)
    import polish_ow_faces_20261201 as _faces  # 2026-12-01 charart lane: mouth pixels (Ember pick)
    _faces.apply_sheet(sheet, [0, 1], 1)
    import char_split_palette_20261201 as _split  # head/body split sprite palette (CHAR-ART-4COLOUR-2026-12-01)
    _split.recolour(sheet, _split.SHEETS["uriel_ow_v2"])
    out_dir = os.path.join(ROOT, "game", "sprites_src", "chars")
    png = os.path.join(out_dir, "uriel_ow_v2.png")
    sheet.save(png, "PNG")
    with open(os.path.join(out_dir, "uriel_ow_v2.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"name": "uriel_ow_v2", "frame_w": 16, "frame_h": 16, "frames": 8, "fps": 6.0}, handle, indent=2)
        handle.write("\n")
    print("uriel_ow_v2: 8 frames, worst tile %d/3 codes, colours %s" % (worst, sorted(v2.colours_in(sheet))))
    if "--sheet" in sys.argv:
        path = sys.argv[sys.argv.index("--sheet") + 1]
        s = 6
        big = Image.new("RGBA", (128 * s, 16 * s * 2), (60, 60, 60, 255))
        for row, name in enumerate(("uriel_ow_v2", "konrad_ow_v2")):
            im = Image.open(os.path.join(out_dir, name + ".png")).convert("RGBA").resize((128 * s, 16 * s), 0)
            big.alpha_composite(im, (0, row * 16 * s))
        big.save(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
