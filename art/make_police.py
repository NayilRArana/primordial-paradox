"""Police overworld sheet police_ow_v1 (2026-12-01): 6 frames of 16 x 16, standing, facing down, in the three entry palette
of art/make_pedestrians.py (k ink, s white, a grey). Frame order = police look index in data/project.json heat:
0 PCSO, 1 Constable, 2 Dog Unit (a lead and a dog), 3 Armed Response (visor), 4 Riot Squad (shield), 5 Detective Inspector (mac).
Reuses the pedestrian body parts; own file so pedestrian art is untouched. Usage: python art/make_police.py ; python -I tools/sync_art.py"""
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
CAP = [".....aaaaaa.....", "....aaaaaaaa....", ".....aaaaaa.....", ".....ssssss.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss......."]
VISOR = [".....aaaaaa.....", "....aaaaaaaa....", "....aaaaaaaa....", ".....kkkkkk.....", ".....kkkkkk.....", ".....ssssss.....", "......ssss......", ".......ss......."]
HAT = ["....aaaaaaaa....", "......aaaa......", ".....aaaaaa.....", ".....ssssss.....", ".....skssks.....", ".....ssssss.....", "......ssss......", ".......ss......."]
VEST = ["....ssssssss....", "...aaaaaaaaaa...", "...ssssssssss...", "...aaaaaaaaaa...", "....ssssssss...."]
TUNIC = ["....aaaaaaaa....", "...aaaaassaaa...", "...aaaassaaaa...", "...aaaaaaaaaa...", "....aaaaaaaa...."]
MAC = ["...aaaaaaaaaa...", "..aaaaaassaaaa..", "..aaaaaaaaaaaa..", "..aaaaaaaaaaaa..", "...aaaaaaaaaa..."]
LEGS = [".....aa..aa.....", ".....aa..aa.....", "....aaa..aaa...."]
LOOKS = [(CAP, VEST), (HAT, TUNIC), (CAP, TUNIC), (VISOR, TUNIC), (VISOR, VEST), (HAT, MAC)]


def frames():
    out = []
    for i, (h, b) in enumerate(LOOKS):
        g = Grid(16, 16)
        for y, row in enumerate(h + b + LEGS):
            g.text(y, row)
        g.outline("k")
        if i == 1:  # truncheon in the right hand
            for y in (9, 10, 11, 12):
                g.put(14, y, "k")
        if i == 2:  # a lead and a dog at the left foot
            for x in (0, 1, 2):
                g.put(x, 14, "k")
            g.put(0, 13, "k")
        if i == 4:  # a shield on the left
            for y in range(8, 14):
                g.put(1, y, "k")
        out.append(g)
    return out


def main():
    fs = frames()
    worst = max(v2.tile_audit(g)[0] for g in fs)
    if worst > 3:
        raise SystemExit("an 8x8 tile carries %d codes; a sprite tile holds 3" % worst)
    sheet = v2.image_of(fs, PALETTE)
    import polish_ow_faces_20261201 as _faces  # 2026-12-01 charart lane: mouth pixels (Ember pick)
    _faces.apply_sheet(sheet, [0, 1, 2, 5], 1)
    out = os.path.join(ROOT, "game", "sprites_src", "chars")
    sheet.save(os.path.join(out, "police_ow_v1.png"), "PNG")
    with open(os.path.join(out, "police_ow_v1.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump({"name": "police_ow_v1", "frame_w": 16, "frame_h": 16, "frames": 6, "fps": 6.0}, h, indent=2)
        h.write("\n")
    print("police_ow_v1: 6 frames, worst tile %d/3 codes" % worst)


if __name__ == "__main__":
    sys.exit(main())
