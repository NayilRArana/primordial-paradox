#!/usr/bin/env python3
"""Phase J 2026-12-13: new bullet sheets for the enemy attack audit (knowledge/ENEMY-ATTACK-AUDIT.md). Hand placed 8x8 (and 16x16) pixel art,
three colours plus transparent per sheet, NES palette colours only, drawn bright because the arena field is dark. Deterministic:
python tools/make_enemy_bullets.py   writes game/sprites_src/bullets/spr_pp_bul_<name>.png and .json (the same sidecar as the other bullets).
Sizes: a sheet is only drawn for a hazard of its own width, so the 8 sheets are 16x8 (two frames) or 32x8 (a spin of four), the 16 sheets 32x16 or 64x16."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "game" / "sprites_src" / "bullets"
C = {"W": (252, 252, 252), "G": (188, 188, 188), "D": (124, 124, 124), "R": (248, 56, 0), "O": (252, 160, 68), "Y": (248, 184, 0),
     "N": (252, 224, 168), "L": (88, 216, 84), "E": (0, 168, 0), "B": (0, 88, 248), "U": (60, 188, 252), "P": (248, 120, 248),
     "T": (172, 124, 0), "K": (80, 48, 0), "S": (184, 248, 24)}


def grid(rows):
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                im.putpixel((x, y), C[ch] + (255,))
    return im


def rot(im, k):
    for _ in range(k % 4):
        im = im.transpose(Image.ROTATE_90)
    return im


def strip(frames):
    w, h = frames[0].size
    s = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.paste(f, (i * w, 0), f)
    return s


def up(im, k=2):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def two(a, b=None):
    return strip([grid(a), grid(b or a)])


def arcs(r0, r1, col1, col2):
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, col in ((r0, col1), (r1, col2)):
        d.arc((-r, 4 - r, r, 4 + r), -65, 65, fill=C[col] + (255,))
        d.arc((-r, 3 - r, r, 3 + r), -65, 65, fill=C[col] + (255,))
    return im


def cuffs(k):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 4, 7, 11), outline=C["G"] + (255,), width=2)
    d.ellipse((8, 4, 15, 11), outline=C["W"] + (255,), width=2)
    d.line((6, 7, 9, 8), fill=C["Y"] + (255,), width=2)
    return rot(im, k)


def beam(k):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 6, 15, 9), fill=C["R"] + (255,))
    d.rectangle((0, 7, 15, 8), fill=C["W"] + (255,))
    for x in range(0, 16, 4):
        d.point((x + (k % 2) * 2, 5), fill=C["O"] + (255,))
        d.point((x + (k % 2) * 2, 10), fill=C["O"] + (255,))
    return im


def mud():
    src = Image.open(OUT / "spr_pp_bul_slime.png").convert("RGBA")
    cols = sorted({p for p in src.getdata() if p[3]}, key=lambda p: sum(p[:3]))
    brown = [C["K"], C["T"], C["N"]]
    m = {c: brown[min(i, 2)] + (255,) for i, c in enumerate(cols)}
    out = src.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if px[x, y][3]:
                px[x, y] = m[px[x, y]]
    return out


def sheets():
    s = {}
    s["baton_spin"] = strip([rot(grid(["........", "........", ".WWWWWW.", "GGWWWWWB", "GGWWWWWB", ".WWWWWW.", "........", "........"]), k) for k in range(4)])
    s["bone"] = two(["........", "WW....WW", "WWWWWWWW", ".GGGGGG.", "WWWWWWWW", "WW....WW", "........", "........"],
                    ["........", "WW....WW", "WWWWWWWW", "GGGGGGGG", "WWWWWWWW", "WW....WW", "........", "........"])
    s["shield"] = two([".UUUUUU.", "UWWWWWWU", "UWUUUUGU", "UWUUUUGU", "UWUUUUGU", "UWUUUUGU", ".UWWWWU.", "..GGGG.."],
                      [".UUUUUU.", "UWWWWWWU", "UWUUUUGU", "UWUUUUGU", "UWUUUUGU", "UWUUUUGU", ".UGGGGU.", "..GGGG.."])
    s["radio"] = strip([arcs(2, 5, "U", "W"), arcs(3, 6, "U", "W")])
    s["siren"] = two(["..RRRR..", ".RRWRRR.", "RRRWRRRR", "RRRRRRRR", "WWWWWWWW", ".WWWWWW.", "........", "........"],
                     ["..BBBB..", ".BBWBBB.", "BBBWBBBB", "BBBBBBBB", "WWWWWWWW", ".WWWWWW.", "........", "........"])
    s["torch"] = two(["...WW...", "...WW...", "..YNNY..", "..YNNY..", ".YYNNYY.", ".YYNNYY.", "YYNNNNYY", "YYYYYYYY"],
                     ["...WW...", "..YWWY..", "..YNNY..", ".YYNNYY.", ".YYNNYY.", "YYNNNNYY", "YYYYYYYY", "........"])
    s["level"] = two(["........", "LLLLLLLL", "LWWEEWWL", "LLLLLLLL", "........", "........", "........", "........"],
                     ["........", "LLLLLLLL", "LWEEWWWL", "LLLLLLLL", "........", "........", "........", "........"])
    s["scarf"] = two(["RRWWRRWW", "RRWWRRWW", "WWRRWWRR", "WWRRWWRR", "..RW.RW.", "..RW.RW.", "..W..W..", "........"],
                     ["WWRRWWRR", "WWRRWWRR", "RRWWRRWW", "RRWWRRWW", ".RW.RW..", ".RW.RW..", ".W..W...", "........"])
    s["pastry"] = two(["........", "..TTTT..", ".TNNNNT.", "TNKKKKNT", "TNKKKKNT", ".TNNNNT.", "..TTTT..", "........"],
                      ["........", "..TTTT..", ".TNNNNT.", "TNKKKKNT", "TNKKKKNT", ".TNNNNT.", "..TTTT..", "N......N"])
    s["ball"] = two([".SSSSSS.", "SSWSSSSS", "SWSSSSSS", "SWSSSSWS", "SSSSSWSS", "SSSSWSSS", ".SSSSSS.", "........"],
                    [".SSSSSS.", "SSSSSWSS", "SSSSSSWS", "SWSSSSWS", "SSWSSSSS", "SSSWSSSS", ".SSSSSS.", "........"])
    s["bottle"] = two(["........", "...UUU..", "UUUUWWUU", "UBBBWWBB", "UBBBBBBB", "UUUUUUUU", "........", "........"],
                      ["........", "...UUU..", "UUUUUWWU", "UBBBBWWB", "UBBBBBBB", "UUUUUUUU", "........", "........"])
    s["hook"] = two(["..GGGG..", "..GWWG..", "..GGGG..", "...GG...", "..GGGG..", "..G..G..", "...GGG..", "........"],
                    ["..GGGG..", "..GWWG..", "..GGGG..", "...GG...", "..GGGG..", ".G....G.", "..GGGG..", "........"])
    s["confetti"] = two(["P...Y..U", "..U...P.", "Y...P...", "...U..Y.", "P..Y....", "..P...U.", "U...Y..P", "....P..."],
                        ["...Y..P.", "U...P...", "..Y...U.", "P...U..Y", "...P..Y.", "U...Y...", "..P...U.", "Y...P..."])
    s["sponge"] = two(["........", ".YYYYYY.", "YYOYYOYY", "YYYYYYYY", "YOYYYOYY", "YYYYYYYY", ".YYYYYY.", "........"],
                      ["........", ".YYYYYY.", "YYYOYYOY", "YYYYYYYY", "YYOYYYOY", "YYYYYYYY", ".YYYYYY.", "........"])
    s["umbrella"] = two(["..BBBB..", ".BUBBUB.", "BBBBBBBB", "B.BB.BB.", "...G....", "...G....", "...G....", "..GG...."],
                        ["..BBBB..", ".BBUBBB.", "BBBBBBBB", ".BB.BB.B", "...G....", "...G....", "...G....", "...GG..."])
    s["chip"] = two(["........", ".YOYYO..", "YYYNYYYO", "YNYYYNYY", "YYYYYYY.", ".OYYYOY.", "........", "........"],
                    ["........", "..OYYOY.", "OYYYNYYY", "YYNYYYNY", ".YYYYYYY", ".YOYYYO.", "........", "........"])
    s["mud"] = mud()
    s["thermos"] = strip([up(grid(["..WW....", "..RR....", ".GGGG...", ".GWWG...", ".GGGG...", ".GWWG...", ".GGGG...", "..GG...."])), up(grid(["........", "..WW....", "..RR....", ".GGGG...", ".GWWG...", ".GGGG...", ".GGGG...", "..GG...."]))])
    s["luggage"] = strip([up(grid(["..TTTT..", "..T..T..", "TTTTTTTT", "TNNNNNNT", "TNYYYYNT", "TNNNNNNT", "TTTTTTTT", ".T....T."])),
                          up(grid(["..TTTT..", "..T..T..", "TTTTTTTT", "TNNNNNNT", "TNYYYYNT", "TNNNNNNT", "TTTTTTTT", "T....T.."]))])
    s["cuffs_spin"] = strip([cuffs(k) for k in range(4)])
    s["beam_spin"] = strip([beam(k) for k in range(4)])
    return s


def main():
    out = OUT
    wrote = []
    for name, im in sheets().items():
        fw = im.height
        frames = im.width // fw
        cols = {p[:3] for p in im.getdata() if p[3]}
        assert len(cols) <= 3 or name == "mud", (name, cols)
        fn = "spr_pp_bul_%s" % name
        im.save(out / (fn + ".png"))
        (out / (fn + ".json")).write_text(json.dumps({"name": fn, "file": fn + ".png", "fps": 5.0, "frame_w": fw, "frame_h": fw, "frames": frames,
                                                    "format": 1, "kind": "dodge_sprite", "title": fn, "transparent": True, "colour_count": 3}, indent=2) + "\n", encoding="utf-8")
        wrote.append(fn)
    print("wrote", len(wrote), "sheets:", ", ".join(wrote))


if __name__ == "__main__":
    main()
