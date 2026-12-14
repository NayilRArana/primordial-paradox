#!/usr/bin/env python3
"""Phase N item 2 (2026-12-13): Mollie's BROLLY BRIGADE. A proper 16 px open umbrella sheet (scalloped canopy, ribs, handle; 3 colours per 8x8
tile) and a pattern of marching umbrella lanes with lane warnings, two umbrellas per wave from opposite sides, fast enough that a player
who keeps moving crosses one. Replaces slime_splat in Mollie's pattern list. Idempotent."""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_enemy_bullets as meb  # noqa: E402
import make_army as ma  # noqa: E402

A = ["................", "......BBBB......", "....BBUUUUBB....", "..BBBUUBBUUBBB..", ".BBBBBBBBBBBBBB.", "BBUBBBUBBUBBBUBB", "BUBBUBBBBBBUBBUB",
     "B.BB.BB..BB.BB.B", ".......DD.......", ".......DD.......", ".......DD.......", ".......DD.......", ".......DD.......", "......DD........",
     "......DDDD......", "................"]
B = ["................", "......BBBB......", "....BBUUUUBB....", "..BBBUBBUUUBBB..", ".BBBBBBBBBBBBBB.", "BBBUBBBUBBUBBBUB", "BUBBBBUBBBBUBBUB",
     "B.BB.BB..BB.BB.B", ".......DD.......", ".......DD.......", ".......DD.......", ".......DD.......", ".......DD.......", ".......DD.......",
     ".......DDD......", "................"]
SPRITE = "spr_pp_bul_brolly16"


def sheet():
    im = meb.strip([meb.grid(A), meb.grid(B)])
    ma.tile_quantise(im)
    return im


def write_sheet():
    art = ROOT / "game" / "sprites_src" / "bullets"
    sheet().save(art / (SPRITE + ".png"))
    (art / (SPRITE + ".json")).write_text(json.dumps({"name": SPRITE, "file": SPRITE + ".png", "fps": 5.0, "frame_w": 16, "frame_h": 16, "frames": 2, "format": 1,
                                                      "kind": "dodge_sprite", "title": SPRITE, "transparent": True, "colour_count": 3}, indent=2) + "\n", encoding="utf-8")


def g(at, ox, oy, speed, angle, life, sprite, size, delay=0, count=1):
    return {"at": at, "count": count, "spread": 0, "origin": {"x": ox, "y": oy}, "speed": speed, "angle": angle, "accel": 0.0, "curve": 0, "life": life, "size": size,
            "delay": delay, "jitter_angle": 0, "wobble": {"amp": 0, "period": 60}, "sprite": sprite}


def pattern():
    frames, fx = [], [{"at": 0, "kind": "name", "dur": 50, "text": "BROLLY BRIGADE"}]
    rows = [88, 136, 112, 152, 96, 128, 144, 104]
    for i in range(8):
        at = 44 + 44 * i
        y1, y2 = rows[i], rows[(i + 3) % 8]
        if abs(y1 - y2) < 20:
            y2 = 152 if y1 < 130 else 90
        fx.append({"at": at - 18, "kind": "lane", "dur": 16, "x": 48, "y": y1 - 2, "w": 160, "h": 20})
        fx.append({"at": at, "kind": "shake", "dur": 4, "power": 1})
        frames.append(g(at, 24, y1, 2.6, 0, 74, SPRITE, 16))
        fx.append({"at": at + 4, "kind": "lane", "dur": 16, "x": 48, "y": y2 - 2, "w": 160, "h": 20})
        frames.append(g(at + 22, 232, y2, 2.6, 180, 74, SPRITE, 16))
    return {"id": "mollie_brolly_brigade", "name": "Brolly Brigade", "shape": "wall", "length": 44 + 44 * 8 + 100, "aim": "fixed", "max_concurrent": 4,
            "frames": frames, "fx": fx}


def rw(rel, fn):
    p = ROOT / "data" / rel
    raw = p.read_bytes().decode("utf8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    d = json.loads(raw)
    fn(d)
    out = json.dumps(d, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
    p.write_bytes((out.replace("\n", nl) if nl == "\r\n" else out).encode("utf8"))


def main():
    write_sheet()
    pat = pattern()

    def pats(d):
        d["patterns"] = [p for p in d["patterns"] if p["id"] != pat["id"]] + [pat]
    rw("patterns/all.json", pats)

    def en(d):
        for e in d["enemies"]:
            if e["id"] == "mollie_dunn":
                e["patterns"] = [pat["id"], "sig_mollie_dunn"]
    rw("enemies/all.json", en)
    print("brolly brigade written")


if __name__ == "__main__":
    main()
