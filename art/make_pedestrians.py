"""Pedestrian overworld sheet ped_ow_v1 (2026-11-30): 8 frames of 16 x 16, one standing figure each, facing down. They are
variants of one generic body (hat, hair, build and a prop), in the three entry palette art/make_uriel_ow.py uses (k ink,
s white, a grey), so they are legal on every ground. Frame 7 is the trench coat bloke by the bins.
Usage: python art/make_pedestrians.py  writes game/sprites_src/chars/ped_ow_v1.png and .json ; then python -I tools/sync_art.py"""
import json
import os
import sys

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


def main():
    fs = frames()
    worst = max(v2.tile_audit(g)[0] for g in fs)
    if worst > 3:
        raise SystemExit("an 8x8 tile carries %d codes; a sprite tile holds 3" % worst)
    sheet = v2.image_of(fs, PALETTE)
    out = os.path.join(ROOT, "game", "sprites_src", "chars")
    sheet.save(os.path.join(out, "ped_ow_v1.png"), "PNG")
    with open(os.path.join(out, "ped_ow_v1.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump({"name": "ped_ow_v1", "frame_w": 16, "frame_h": 16, "frames": 8, "fps": 6.0}, h, indent=2)
        h.write("\n")
    print("ped_ow_v1: 8 frames, worst tile %d/3 codes" % worst)


if __name__ == "__main__":
    sys.exit(main())
