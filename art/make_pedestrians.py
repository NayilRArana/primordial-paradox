"""Pedestrian overworld sheet ped_ow_v1 (2026-11-30, 30 frames since 2026-12-01: 8 grey base figures plus one look per type): 8 frames of 16 x 16, one standing figure each, facing down. They are
variants of one generic body (hat, hair, build and a prop), in the three entry palette art/make_uriel_ow.py uses (k ink,
s white, a grey), so they are legal on every ground. Frame 7 is the trench coat bloke by the bins.
Usage: python art/make_pedestrians.py  writes game/sprites_src/chars/ped_ow_v1.png and .json ; then python -I tools/sync_art.py"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from make_characters import Grid  # noqa: E402
import make_characters_v2 as v2  # noqa: E402

PALETTE = {"k": v2.INK, "s": v2.WHITE, "a": v2.GREY}
HEADS = {
 "hair": ["................", "......aaaa......", ".....aaaaaa.....", ".....assssa.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss......."],
 "cap": ["................", ".....aaaaaa.....", "....aaaaaaaa....", ".....ssssss.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss......."],
 "bald": ["................", "................", "......ssss......", ".....ssssss.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss......."],
 "hat": ["....aaaaaaaa....", "......aaaa......", ".....aaaaaa.....", ".....ssssss.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss......."],
}
BODIES = {
 "coat": ["....aaaaaaaa....", "...aaaaaaaaaa...", "...aaaassaaaa...", "...aaaaaaaaaa...", "....aaaaaaaa...."],
 "shirt": ["....ssssssss....", "...ssssssssss...", "...sssssssssss..", "...ssssssssss...", "....ssssssss...."],
 "stripe": ["....ssssssss....", "...aaaaaaaaaa...", "...ssssssssss...", "...aaaaaaaaaa...", "....ssssssss...."],
 "wide": ["...aaaaaaaaaa...", "..aaaaaaaaaaaa..", "..aaaaaaaaaaaa..", "..aaaaaaaaaaaa..", "...aaaaaaaaaa..."],
}
LEGS = [".....aa..aa.....", ".....aa..aa.....", "....aaa..aaa...."]
VARIANTS = [("hair", "shirt"), ("cap", "stripe"), ("bald", "wide"), ("hat", "shirt"), ("hair", "stripe"), ("cap", "coat"), ("bald", "coat"), ("hat", "coat")]


def frames():
    out = []
    for i, (h, b) in enumerate(VARIANTS):
        g = Grid(16, 16)
        for y, row in enumerate(HEADS[h] + BODIES[b] + LEGS):
            g.text(y, row)
        g.outline("k")
        if i % 3 == 0:  # a carrier bag in the right hand
            for y in (11, 12, 13):
                g.put(14, y, "k")
        out.append(g)
    return out


# ---- per type looks (2026-12-01): frames 8 and up, in the order of tools/ped_roster.py ROSTER. Each frame has its own
# three code palette (k ink, s skin, a cloth), so the clothes colour and a held prop tell the types apart.
HAIRK = [r.replace("a", "k") for r in HEADS["hair"]]
HEADS["hairk"] = HAIRK
BODY2 = {
 "plain": ["....aaaaaaaa....", "...aaaaaaaaaa...", "...aaaaaaaaaa...", "...aaaaaaaaaa...", "....aaaaaaaa...."],
 "stripe": ["....aaaaaaaa....", "...kkkkkkkkkk...", "...aaaaaaaaaa...", "...kkkkkkkkkk...", "....aaaaaaaa...."],
 "coat": ["....aaaaaaaa....", "...aaaaakaaaa...", "...aaaaakaaaa...", "...aaaaakaaaa...", "....aaaaaaaa...."],
 "wide": ["...aaaaaaaaaa...", "..aaaaaaaaaaaa..", "..aaaaakaaaaaa..", "..aaaaaaaaaaaa..", "...aaaaaaaaaa..."],
}
SKIN = {"light": "#fcd8a8", "tan": "#d8a060", "deep": "#a86428", "white": "#fcfcfc"}
BIG_HAT = ["...aaaaaaaaaa...", "..aaaaaaaaaaaa..", ".....ssssss.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss.......", "................"]
GULL = ["................", "................", "................", "......sss.......", ".....sskss......", "....kksss.......", ".....ssss.......",
        "....sssssaa.....", "...ssssssaaa....", "..sssssssaaaa...", "..sssssssaaaaa..", "...ssssssaaa.aa.", "....sssss....a..",
        ".....k..k.......", ".....k..k.......", "....kk.kk......."]


def _tote(g): g.fill(13, 10, 15, 13, "k"); g.put(14, 9, "k"); g.put(14, 11, "s")
def _bag(g): g.fill(13, 12, 14, 14, "k"); g.put(13, 13, "s")
def _cone(g): g.fill(13, 9, 15, 9, "k"); g.fill(14, 10, 14, 11, "k"); g.put(14, 8, "s"); g.put(15, 8, "s")
def _pint(g): g.fill(14, 10, 14, 12, "k"); g.fill(15, 10, 15, 12, "s"); g.put(15, 9, "k")
def _board(g): g.fill(13, 9, 15, 12, "k"); g.put(14, 10, "s"); g.put(14, 11, "s")
def _ladder(g):
    g.fill(0, 4, 0, 15, "k"); g.fill(2, 4, 2, 15, "k")
    for y in (6, 9, 12, 15): g.put(1, y, "k")
def _flask(g): g.fill(14, 10, 15, 12, "k"); g.put(15, 10, "s")
def _map(g): g.fill(13, 9, 15, 11, "s"); g.put(14, 10, "k")
def _camera(g): g.fill(6, 9, 9, 10, "k"); g.put(7, 9, "s")
def _paper(g): g.fill(13, 10, 15, 12, "s"); g.put(14, 11, "k"); g.put(13, 9, "k"); g.put(15, 9, "k")
def _sash(g): g.stroke(4, 8, 11, 12, "k", 1); g.put(7, 0, "s"); g.put(9, 0, "s")
def _detector(g): g.stroke(14, 5, 14, 14, "k", 1); g.fill(13, 14, 15, 15, "k"); g.put(14, 14, "s")
def _guitar(g): g.fill(12, 10, 15, 13, "k"); g.put(13, 11, "s"); g.stroke(14, 6, 14, 10, "k", 1)
def _dog(g): g.fill(11, 13, 15, 15, "k"); g.put(12, 12, "k"); g.put(15, 12, "k"); g.put(13, 14, "s")
def _bike(g):
    g.fill(11, 11, 15, 15, "k")
    for p in ((12, 12), (13, 12), (14, 12), (12, 13), (14, 13), (12, 14), (13, 14), (14, 14)):
        g.px.pop(p, None)
    g.put(13, 13, "s")
def _can(g): g.fill(14, 10, 14, 11, "s"); g.put(14, 12, "k")
def _none(g): pass


# id: (head, body, skin, cloth, prop)
LOOKS = {
 "ped_soton_student": ("hairk", "coat", "light", "#0000bc", _tote),
 "ped_solent_student": ("cap", "plain", "light", "#f83800", _bag),
 "ped_chip_shop": ("bald", "wide", "tan", "#fcfcfc", _cone),
 "ped_landlord": ("bald", "wide", "tan", "#00a844", _pint),
 "ped_foreman": ("hat", "stripe", "light", "#f8b800", _board),
 "ped_ladder": ("hairk", "coat", "light", "#fc7460", _ladder),
 "ped_saints_fan": ("cap", "stripe", "light", "#f83800", _flask),
 "ped_pompey_fan": ("cap", "plain", "light", "#0058f8", _map),
 "ped_cruise_tourist": ("bighat", "plain", "light", "#f8d878", _camera),
 "ped_greggs": ("cap", "coat", "tan", "#3cbcfc", _paper),
 "ped_warden": ("cap", "coat", "light", "#545454", _board),
 "ped_gull_thief": ("gull", "", "white", "#bcbcbc", _none),
 "ped_spoons": ("bald", "wide", "light", "#a81000", _pint),
 "ped_hen_do": ("hairk", "stripe", "light", "#f878f8", _sash),
 "ped_ferry": ("hairk", "coat", "deep", "#005800", _can),
 "ped_wi_lady": ("hat", "plain", "light", "#b8f8b8", _paper),
 "ped_mudlark": ("hat", "coat", "light", "#503000", _detector),
 "ped_busker": ("hat", "wide", "light", "#7800bc", _guitar),
 "ped_dog_walker": ("hairk", "plain", "light", "#00a800", _dog),
 "ped_sotonian": ("cap", "plain", "light", "#3cbcfc", _can),
 "ped_cyclist": ("cap", "stripe", "light", "#f8d800", _bike),
 "ped_crane_op": ("hat", "wide", "tan", "#f87858", _flask),
}


def look_index(ped_id):
    """The frame of ped_ow_v1 a pedestrian type is drawn with (frames 0 to 7 are the generic crowd and the dealer)."""
    return 8 + list(LOOKS).index(ped_id)


def type_frame(ped_id):
    head, body, skin, cloth, prop = LOOKS[ped_id]
    g = Grid(16, 16)
    if head == "gull":
        for y, row in enumerate(GULL):
            g.text(y, row)
    else:
        rows = (BIG_HAT if head == "bighat" else HEADS[head]) + BODY2[body] + LEGS
        for y, row in enumerate(rows):
            g.text(y, row)
        prop(g)
    g.outline("k")
    pal = {"k": v2.INK, "s": SKIN[skin], "a": cloth}
    return g, pal


def main():
    fs = frames()
    worst = max(v2.tile_audit(g)[0] for g in fs)
    extra = [type_frame(i) for i in LOOKS]
    worst = max([worst] + [v2.tile_audit(g)[0] for g, _ in extra])
    if worst > 3:
        raise SystemExit("an 8x8 tile carries %d codes; a sprite tile holds 3" % worst)
    sheet = v2.image_of(fs, PALETTE, walk_polish=False)  # standing figures: no side walk stride
    wide = Image.new("RGBA", (16 * (8 + len(extra)), 16), (0, 0, 0, 0))
    wide.alpha_composite(sheet, (0, 0))
    for n, (g, pal) in enumerate(extra):
        wide.alpha_composite(g.to_image(pal), (16 * (8 + n), 0))
    # frame 7 is the dealer by the bins: a brown trench coat, skin showing
    cell = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cell.alpha_composite(fs[7].to_image({"k": v2.INK, "s": SKIN["light"], "a": "#503000"}), (0, 0))
    wide.paste(cell, (16 * 7, 0))
    sheet = wide
    # 2026-12-01 charart lane: a mouth on the grey pedestrians (frames 0 to 6), then every colour snapped to the 2C02 palette, so the
    # sheet regenerates from this file with its fixes (tools/polish_ow_faces_20261201.py, tools/polish_ped_palette_20261201.py).
    import polish_ow_faces_20261201 as _faces
    import polish_ped_palette_20261201 as _snap
    _faces.apply_sheet(sheet, list(range(0, 7)), 1)
    _snap.snap(sheet)
    out = os.path.join(ROOT, "game", "sprites_src", "chars")
    sheet.save(os.path.join(out, "ped_ow_v1.png"), "PNG")
    with open(os.path.join(out, "ped_ow_v1.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump({"name": "ped_ow_v1", "frame_w": 16, "frame_h": 16, "frames": 8 + len(extra), "fps": 6.0}, h, indent=2)
        h.write("\n")
    print("ped_ow_v1: %d frames, worst tile %d/3 codes" % (8 + len(extra), worst))


if __name__ == "__main__":
    sys.exit(main())
