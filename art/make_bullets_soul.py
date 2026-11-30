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
 "spr_pp_bul_mop": (("$30", "$21", "$22"), 5, [   # navy sailor: mop on its handle, strands shedding drips
  ["...aa...", "...aa...", ".aaaaaa.", "abababab", "a.b.b.b.", "..b.c.b.", "..c...c.", "........"],
  ["...aa...", "...aa...", ".aaaaaa.", "abababab", ".b.b.b.a", "c.b.c.b.", "..c...c.", "....c..."]]),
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

# Lane PATTERNS (2026-11-28): the eight attacks that had no recipe. Frames 2 and 3 are the alt pair (feather, puddle,
# shards) the arena draws while a hazard is still or fluttering; see pp_arena_bullet_sprite.
BUL.update({
 "spr_pp_bul_rat": (("$10", "$00", "$35"), 6, [   # deck rat, faces left (the arena mirrors it when it runs right)
  ["........", "........", "..aa....", ".aaaaa..", "caaaaaa.", ".bbbbbbc", "..b.b..c", "........"],
  ["........", "........", "..aa....", ".aaaaa..", "caaaaaa.", ".bbbbbbc", ".b..b.c.", "........"]]),
 "spr_pp_bul_gull": (("$30", "$10", "$28"), 5, [  # gull diving, wings up then down; then a shed feather
  ["a......a", "aa....aa", ".aaaaaa.", "..abba..", "..bbbb..", "...cc...", "........", "........"],
  ["........", "........", "aa....aa", ".aaaaaa.", "..abba..", "..bbbb..", "...cc...", "........"],
  ["......aa", ".....aab", "....aab.", "...aab..", "..aab...", ".cab....", "c.......", "........"],
  ["aa......", "baa.....", ".baa....", "..baa...", "...baa..", "....bac.", ".....c..", "........"]]),
 "spr_pp_bul_knot": (("$27", "$37", "$17"), 5, [  # rope loop tightening into a knot
  ["..aaaa..", ".abbbba.", "ab....ba", "ab....ba", "ac....ca", ".acbbca.", "..cccc..", "........"],
  ["..aaaa..", ".abbbba.", "ab.cc.ba", "ab.cc.ba", "ac....ca", ".acbbca.", "..cccc..", "........"]]),
 "spr_pp_bul_slime": (("$2A", "$3A", "$19"), 5, [  # bilge slime glob; then the puddle it leaves
  ["...bb...", "..abba..", ".aabbaa.", ".aaaaaa.", ".aaaacc.", "..aacc..", "...cc...", "........"],
  ["........", "...bb...", "..abba..", ".aabbaa.", ".aaaaaa.", ".aaaacc.", "..aacc..", "...cc..."],
  ["........", "........", "...bb...", ".aabbaa.", "aaaaaaaa", "aaccaaca", ".cccccc.", "........"],
  ["........", "........", "..abba..", ".aabbaa.", "aaaaaaaa", "acaaccaa", "..cccc..", "........"]]),
 "spr_pp_bul_whistle": (("$30", "$21", "$22"), 5, [  # petty officer whistle blast: an expanding sound ring
  ["..aaaa..", ".abbbba.", "ab....ba", "ab....ba", "ab....ba", "ab....ba", ".abbbba.", "..aaaa.."],
  ["..aaaa..", ".abbbba.", "ab.cc.ba", "ab.cc.ba", "ab....ba", "ab....ba", ".abbbba.", "..aaaa.."]]),
 "spr_pp_bul_rum": (("$1A", "$30", "$28"), 5, [  # Morgan's rum bottle; then glass shards
  ["...cc...", "...aa...", "..abaa..", ".aaaaaa.", ".acccca.", ".aaaaaa.", ".aaaaaa.", "..aaaa.."],
  ["...cc...", "...aa...", "..aaba..", ".aaaaaa.", ".acccca.", ".aaaaaa.", ".aaaaaa.", "..aaaa.."],
  ["........", "..a.....", "...b..a.", "a...c...", "...a..b.", "..b.....", "......a.", "........"],
  ["........", "......a.", "..b.....", "...a..c.", "b.......", "...b..a.", "..a.....", "........"]]),
 "spr_pp_bul_cutlass": (("$30", "$21", "$10"), 5, [  # Morgan's cutlass: a bright steel crescent
  ["...aaaa.", ".aabbbba", "abbbcc.a", "abcc....", "acc.....", "c.......", "........", "........"],
  ["...aaaa.", ".aabbbba", "abbcc..a", "abcc....", "acc.....", "c.......", "........", "........"]]),
})
_CREST = ["......aaaa......", "....aaabbbaa....", "...aabbbbbbbaa..", "..aabbbbbbbbbba.", ".aabbbbbbbbbbbba",
          ".abbbbbbbbbbbbba", "aabbbbbbbbbbbbba", "abbbbbbbbbbbbbbb", "abbbbbbbbbbbbbbb", "bbbbbbbbbbbbbbbb",
          "bbcbbbbbbbbbbcbb", "bbbbbbbbbcbbbbbb", "cbbbbbbbbbbbbbbc", "ccbbbbbbbbbbbbcc", "cccccbbbbbbbcccc",
          ".ccccccccccccccc"]
# the 16 px rogue wave crest: foam rolls one pixel along the top six rows on frame 1
_CREST1 = [r[-1] + r[:-1] for r in _CREST[:6]] + _CREST[6:]
BUL["spr_pp_bul_wave"] = (("$30", "$2C", "$12"), 4, [_CREST, _CREST1])

# POLISH GODLY (2026-11-30): spectacle sprites for Percy, drawn by code because they are big or spin. Names ending in
# _spin play every frame (pp_arena_draw); the others use the usual pair. a, b, c are the three colours of the tuple.
import math

def _grid(n, fn):
    return ["".join(fn(x, y) for x in range(n)) for y in range(n)]

def _tsunami(ph):
    def px(x, y):
        edge = 4 + int(2.4 * math.sin(y * 0.7 + ph))
        if x < 1 + int(1.6 * math.sin(y * 0.9 + ph + 1.0) + 1.6):
            return "."
        if x < edge:
            return "a"
        if y < 2 and (x + ph * 3) % 5 < 3:
            return "a"
        if y % 8 == 3 and 7 < x < 27 and math.sin(x * 0.8 + ph * 2) > -0.2:
            return "a"
        if y % 8 == 6 and 6 < x:
            return "c"
        if y > 27 or (x > 24 and y % 4 == 1):
            return "c"
        return "b"
    return _grid(32, px)

def _bolt(frame):
    jit = (0, 1, 0, -1)[frame]
    def px(x, y):
        zig = abs(((y + 4) % 16) - 8) - 4
        cx = 8 + (zig * 3) // 4 + jit
        d = x - cx
        if d in (0, 1):
            return "b"
        if d in (-1, 2):
            return "a"
        if (x * 7 + y * 5 + frame * 3) % 23 == 0 and abs(d) < 6:
            return "c"
        return "."
    return _grid(16, px)

def _trident(frame):
    spread = (5, 3, 1, 3)[frame]
    def px(x, y):
        if y in (7, 8) and x >= 4:
            return "b" if x < 14 else "a"
        for off in (-spread, 0, spread):
            row = 7 + off if off <= 0 else 8 + off
            if y == row and x < 7:
                return "a" if x < 3 else "b"
        if x in (6, 7) and (7 - spread) <= y <= (8 + spread):
            return "c"
        if x == 12 and y in (6, 9):
            return "c"
        return "."
    return _grid(16, px)

def _blade(frame):
    th = math.radians(90 * frame)
    ox, oy = 2.6 * math.cos(th), 2.6 * math.sin(th)
    def px(x, y):
        px_, py_ = x - 7.5, y - 7.5
        if px_ * px_ + py_ * py_ > 7.4 * 7.4:
            return "."
        if (px_ - ox) ** 2 + (py_ - oy) ** 2 <= 6.1 * 6.1:
            return "."
        return "a" if px_ * px_ + py_ * py_ > 5.6 * 5.6 else ("b" if px_ * px_ + py_ * py_ > 3.4 * 3.4 else "c")
    return _grid(16, px)

def _swirl(frame):
    base = frame * math.radians(30)
    on = {(round(3.4 + 3 * math.cos(base + k * 2.094 + r * 0.5)), round(3.4 + 3 * math.sin(base + k * 2.094 + r * 0.5))) for k in range(3) for r in range(3)}
    def px(x, y):
        if (x, y) in on:
            return "a"
        if abs(x - 3.5) < 1.5 and abs(y - 3.5) < 1.5:
            return "b"
        return "."
    return _grid(8, px)

BUL.update({
 "spr_pp_bul_tsunami": (("$30", "$2C", "$12"), 4, [_tsunami(0.0), _tsunami(1.3)]),                       # 32 px tidal wall, foam front runs left
 "spr_pp_bul_bolt_spin": (("$21", "$30", "$11"), 14, [_bolt(i) for i in range(4)]),                       # 16 px jagged lightning, flickers
 "spr_pp_bul_trident_spin": (("$28", "$2C", "$30"), 12, [_trident(i) for i in range(4)]),                 # spinning trident, points left
 "spr_pp_bul_blade_spin": (("$30", "$2C", "$12"), 12, [_blade(i) for i in range(4)]),                     # crescent wave blade
 "spr_pp_bul_swirl_spin": (("$30", "$2C", "$12"), 12, [_swirl(i) for i in range(4)]),                     # whirlpool arm, spins
})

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
    fw = len(frames[0][0])
    img = Image.new("RGBA", (fw * len(frames), fw), (0, 0, 0, 0))
    used = set()
    for fi, rows in enumerate(frames):
        assert len(rows) == fw, (name, fi, "rows")
        for y, row in enumerate(rows):
            assert len(row) == fw, (name, fi, y, row)
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                img.putpixel((fi * fw + x, y), rgb[ch] + (255,))
                used.add(ch)
        distinct = {img.getpixel((fi * fw + x, y))[:3] for y in range(fw) for x in range(fw) if img.getpixel((fi * fw + x, y))[3]}
        assert len(distinct) <= 3, (name, fi, "more than 3 colours")
        assert distinct <= set(PAL_RGB), (name, fi, "off palette")
    return img, {"name": name, "file": name + ".png", "fps": float(fps), "frame_w": fw, "frame_h": fw, "frames": len(frames)}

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
        h = sum(i.height * Z + pad for _, i in built) + pad
        out = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        yy = pad
        for name, img in built:
            out.alpha_composite(img.resize((img.width * Z, img.height * Z), Image.NEAREST), (pad, yy))
            yy += img.height * Z + pad
        out.convert("RGB").save(sheet)
        print("contact sheet", sheet)

if __name__ == "__main__":
    main()
