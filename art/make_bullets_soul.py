"""Dodge bullets and the SOUL marker (card BULLETS-AND-SOUL, 2026-11-28).
Hand drawn 8x8 pixel grids, 3 colours plus transparency per sprite, colours from data/nes_palette.json.
Writes game/sprites_src/bullets/<name>.png + .json, mirrors to game/datafiles/art, upserts title_manifest.json,
and renders a 4x contact sheet on black. Usage: python art/make_bullets_soul.py [--sheet PATH]
Design and the story reading of each sprite: knowledge/BULLETS-AND-SOUL-2026-11-28.md"""
import json, sys
from pathlib import Path
from PIL import Image

CRLF = chr(13) + chr(10)
ROOT = Path(__file__).resolve().parent.parent
PAL = {e["code"]: e["hex"] for e in json.load(open(ROOT / "data" / "nes_palette.json", encoding="utf-8"))["entries"]}
SRC = ROOT / "game" / "sprites_src" / "bullets"
DST = ROOT / "game" / "datafiles" / "art"

def hx(code):
    h = PAL[code].lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# name -> (colours a b c as NES codes, fps, [frame grids of 8 strings])
BUL = {
 "spr_pp_bul_mop": (("$30", "$21", "$22"), 5, [   # navy sailor: wet mop head shedding drips
  ["a.aa.a.a", "aaaaaaaa", "abababab", ".bbbbbb.", "..bccb..", "...cc...", "...c....", "........"],
  ["aa.a.aa.", "aaaaaaaa", "babababa", ".bbbbbb.", "...bb...", "...cc...", "...cc...", "....c..."]]),
 "spr_pp_bul_tide": (("$31", "$2C", "$12"), 5, [  # percy tide rain: a falling seawater drop
  ["...a....", "...ab...", "..abb...", "..abbb..", ".abbbbc.", ".bbbbbcc", "..bbbcc.", "...cc..."],
  ["........", "...a....", "...ab...", "..abbb..", ".abbbbc.", "abbbbbcc", ".bbbbcc.", "..cccc.."]]),
 "spr_pp_bul_crest": (("$30", "$2C", "$12"), 5, [  # percy breakwater: a wave crest with foam, runs left
  ["..aaa...", ".aabba..", "aabbbba.", "abbbbbba", "bbbbbbbb", "cbbbbbbc", "ccbbbbcc", ".cccccc."],
  ["...aaa..", "..aabba.", ".aabbbba", "abbbbbba", "bbbbbbbb", "bcbbbbcb", "cccbbccc", "..cccc.."]]),
 "spr_pp_bul_prong": (("$38", "$2C", "$30"), 5, [  # percy trident fan: a trident head, points left
  ["........", "cbba....", "..ba....", "cbbaaaaa", "..ba....", "cbba....", "........", "........"],
  ["........", "cbba....", "..ba..c.", "cbbaaaaa", "..ba.c..", "cbba....", "........", "........"]]),
 "spr_pp_bul_stamp": (("$10", "$16", "$30"), 5, [  # petty officer rubber stamps: handle, red pad
  ["..aaaa..", "...aa...", "...aa...", ".aaaaaa.", "bbbbbbbb", "bcbbbbcb", "bbbbbbbb", ".bbbbbb."],
  ["..aaaa..", "...aa...", "...aa...", ".aaaaaa.", "bbbbbbbb", "bbcbbcbb", "bbbbbbbb", ".bbbbbb."]]),
 "spr_pp_bul_clipboard": (("$17", "$30", "$10"), 5, [  # petty officer flying clipboards, run left
  ["..cccc..", "aaaaaaaa", "abbbbbba", "abcbcbba", "abbbbbba", "abcbcbba", "abbbbbba", "aaaaaaaa"],
  ["..cccc.b", "aaaaaaaa", "abbbbbba", "abcbbcba", "abbbbbba", "abcbcbba", "abbbbbba", "aaaaaaaa"]]),
 "spr_pp_bul_paper": (("$30", "$10", "$16"), 5, [  # petty officer loose paperwork: a fluttering sheet
  ["..aaaa..", ".abbbbaa", ".aaaaaa.", ".abbbba.", ".aaaaaa.", ".abbcba.", ".aaaaaa.", "..aaaa.."],
  ["a.......", "aaaa....", "abbaaa..", ".aaabaa.", "..aabbba", "...aaaaa", "....aaa.", "........"]]),
}

# SOUL: 4 frames each: 0 idle, 1 pulse, 2 hit flash (every pixel white), 3 trail (every pixel the dark shade).
HEART = [".aa..aa.", "aaaaaaaa", "aaaaaaaa", "aaaaaaaa", ".aaaaaa.", "..aaaa..", "...aa...", "........"]
def soul_frames(rows0, rows1):
    flash = [r.replace("a", "b").replace("c", "b") for r in rows0]
    trail = [r.replace("a", "c").replace("b", "c") for r in rows0]
    return [rows0, rows1, flash, trail]
SOUL = {
 # hero: the unassigned god; a plain heart cut by Dad's Good Knife (the hero's own weapon)
 "spr_pp_soul_hero": (("$21", "$30", "$22"), 4, soul_frames(
  [".aa..aa.", "aaaaaaba", "aaaaabaa", "aaaabaaa", "aaabaaaa", ".cbaaaa.", "..caaa..", "...aa..."],
  [".aa..aa.", "aaaaaaba", "aaaaabaa", "aaaabaaa", "aaabaaaa", ".cbaaaa.", "..caac..", "...aa..."])),
 # Konrad, Kronos: an hourglass, amber; the sand moves
 "spr_pp_soul_konrad": (("$28", "$30", "$17"), 4, soul_frames(
  [".aa..aa.", "aaaaaaaa", "aabbbbaa", "aaabbaaa", "aaabbaaa", ".abbbba.", "..acca..", "...cc..."],
  [".aa..aa.", "aaaaaaaa", "aabbbbaa", "aaabbaaa", "aaabcaaa", ".abbbba.", "..acca..", "...cc..."])),
 # Zander, Zeus: a thunderbolt, light blue; the bolt crackles
 "spr_pp_soul_zander": (("$21", "$30", "$12"), 4, soul_frames(
  [".aa..aa.", "aaaaaaaa", "aaaabbaa", "aaabbaaa", ".aabbbb.", "..aabaa.", "...aa...", "...cc..."],
  [".ca..ac.", "aaaaaaaa", "aaaabbaa", "aaabbaaa", ".aabbbb.", "..aabaa.", "...aa...", "...cc..."])),
 # Percy, Poseidon: a trident, sea teal; spray over the notch
 "spr_pp_soul_percy": (("$2C", "$30", "$12"), 4, soul_frames(
  [".aa..aa.", "ababbaba", "abbbbbba", "aaabbaaa", "aaabbaaa", ".aabbaa.", "..aaaa..", "...cc..."],
  [".aac..aa", "ababbaba", "abbbbbba", "aaabbaaa", "aaabbaaa", ".aabbaa.", "..aaaa..", "...cc..."])),
 # Hadrian, Hades: a bident, cold violet; a gem glint at the point
 "spr_pp_soul_hadrian": (("$23", "$30", "$03"), 4, soul_frames(
  [".aa..aa.", "aabaabaa", "aabaabaa", "aabbbbaa", "aaabbaaa", ".aabbaa.", "..aaaa..", "...cc..."],
  [".aa..aa.", "aabaabaa", "aabaabaa", "aabbbbaa", "aaabbaaa", ".aabbaa.", "..aaaa..", "...cc..."])),
}
# the "c" shade must differ from a (trail frame reads as a darker ghost) and flash reads white via b.

def build(name, spec):
    cols, fps, frames = spec
    rgb = {"a": hx(cols[0]), "b": hx(cols[1]), "c": hx(cols[2])}
    img = Image.new("RGBA", (8 * len(frames), 8), (0, 0, 0, 0))
    used = set()
    for fi, rows in enumerate(frames):
        assert len(rows) == 8, (name, fi, "rows")
        for y, row in enumerate(rows):
            assert len(row) == 8, (name, fi, y, row)
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                img.putpixel((fi * 8 + x, y), rgb[ch] + (255,))
                used.add(ch)
        distinct = {img.getpixel((fi * 8 + x, y))[:3] for y in range(8) for x in range(8) if img.getpixel((fi * 8 + x, y))[3]}
        assert len(distinct) <= 3, (name, fi, "more than 3 colours")
        assert distinct <= set(PAL_RGB), (name, fi, "off palette")
    return img, {"name": name, "file": name + ".png", "fps": float(fps), "frame_w": 8, "frame_h": 8, "frames": len(frames)}

PAL_RGB = {hx(c) for c in PAL}

def main():
    sheet = None
    if "--sheet" in sys.argv:
        sheet = Path(sys.argv[sys.argv.index("--sheet") + 1])
    SRC.mkdir(parents=True, exist_ok=True)
    manifest_path = DST / "title_manifest.json"
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    rows = {r["name"]: r for r in manifest["animations"]}  # dict keeps the original order; new names append
    built = []
    for name, spec in list(BUL.items()) + list(SOUL.items()):
        img, entry = build(name, spec)
        img.save(SRC / (name + ".png")); img.save(DST / (name + ".png"))
        side = dict(entry, format=1, kind="dodge_sprite", title=name, transparent=True, colour_count=3)
        json.dump(side, open(SRC / (name + ".json"), "w", encoding="utf-8"), indent=2)
        rows[name] = entry
        built.append((name, img))
    manifest["animations"] = list(rows.values())
    json.dump(manifest, open(manifest_path, "w", encoding="utf-8", newline=CRLF), indent=2, sort_keys=True)
    print("built", len(built), "sprites; all <= 3 colours per frame, all on the 2C02 palette")
    if sheet:
        Z, pad = 4, 8
        w = max(i.width for _, i in built) * Z + pad * 2
        h = (8 * Z + pad) * len(built) + pad
        out = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        for k, (name, img) in enumerate(built):
            out.alpha_composite(img.resize((img.width * Z, img.height * Z), Image.NEAREST), (pad, pad + k * (8 * Z + pad)))
        out.convert("RGB").save(sheet)
        print("contact sheet", sheet)

if __name__ == "__main__":
    main()
