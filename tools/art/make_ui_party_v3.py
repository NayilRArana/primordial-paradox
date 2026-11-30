#!/usr/bin/env python3
"""make_ui_party_v3.py: the party member frame, 24 x 32, drawn inside scene_ui sp1.

Why this exists
---------------
Row spr_pp_ui_party of data/sprite_redraw_queue.json. The shipped sheet
(game/sprites_src/ui/spr_pp_ui_party.png, written 2026-10-27 by tools/art/make_ui_nes.py) spends
$0F, $00 and $30, which is scene_ui sp1 exactly, so it is NES legal and 108 of its 108 outer
boundary pixels are the darkest entry. It still fails the row's own check, palette_synergy, on one
pair: the frame's body is $00 grey and the ground it is drawn on (the battle screen's sky band) is
$0F, and the tool reads those as the same hue on the same luminance row, so the block's fill has no
separation from what it sits on.

The earlier redraw in output/redraws (card t_09e10c47) cannot be the answer any more: scene_ui was
re-solved on card t_299de3bc, sp1 is now $0F $00 $30 rather than $00 $30 $28, and that drawing needs
$00 $28 in two 8x8 tiles, which no ui sprite palette carries today (measured 2026-11-15: 2 uncovered
tiles, 2 failing pairs).

This drawing keeps the same three entries and moves which one fills the body: $0F is the outline,
$30 white is the fill (row 3 on the 2C02's grey ramp, 21:1 on a $0F ground), $00 grey is the bevel
and the member silhouette. No entry is added, no scene palette moves, and the name still belongs to
tools/art/make_ui_nes.py, so this tool writes the scratch redraw path only.

Usage:
    python tools/art/make_ui_party_v3.py                 # write output/redraws/spr_pp_ui_party.png
    python tools/art/make_ui_party_v3.py --out <path>
    python tools/art/make_ui_party_v3.py --check         # prove the shipped grid, print numbers
"""

from __future__ import annotations

import argparse
import os
import sys

from PIL import Image

W, H = 24, 32

# Hand authored, 32 rows of 24. '.' transparent, 'K' $0F ink, 'W' $30 white, 'G' $00 grey.
GRID = [
    "..KKKKKKKKKKKKKKKKKKKK..",
    ".KWWWWWWWWWWWWWWWWWWWWK.",
    "KWGGGGGGGGGGGGGGGGGGGGWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWGGGGWWWWWWWWWWWK",
    "KWWWWWWGGGGGGWWWWWWWWWWK",
    "KWWWWWWGGGGGGWWWWWWWWWWK",
    "KWWWWWWWGGGGWWWWWWWWWWWK",
    "KWWWWWWWWGGWWWWWWWWWWWWK",
    "KWWWWWWWGGGGWWWWWWWWWWWK",
    "KWWWWWWGGGGGGWWWWWWWWWWK",
    "KWWWWWWGGGGGGWWWWWWWWWWK",
    "KWWWWWWGGGGGGWWWWWWWWWWK",
    "KWWWWWWGGGGGGWWWWWWWWWWK",
    "KWWWWWWWGGGGWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    "KWWGGGGGGGGGGGGGGGGGGWWK",
    "KWGGGGGGGGGGGGGGGGGGGGWK",
    "KWWWWWWWWWWWWWWWWWWWWWWK",
    ".KWWWWWWWWWWWWWWWWWWWWK.",
    "..KKKKKKKKKKKKKKKKKKKK..",
]

COLOURS = {
    "K": (0x00, 0x00, 0x00, 0xFF),   # $0F the shared backdrop, the outline
    "W": (0xFC, 0xFC, 0xFC, 0xFF),   # $30 white, the fill
    "G": (0x7C, 0x7C, 0x7C, 0xFF),   # $00 grey, the bevel and the silhouette
}
TRANSPARENT = (0, 0, 0, 0)


def validate() -> None:
    if len(GRID) != H:
        raise SystemExit("grid has %d rows, wanted %d" % (len(GRID), H))
    for i, row in enumerate(GRID):
        if len(row) != W:
            raise SystemExit("row %d has %d columns, wanted %d" % (i, len(row), W))
        bad = set(row) - set(COLOURS) - {"."}
        if bad:
            raise SystemExit("row %d carries unknown marks %r" % (i, sorted(bad)))


def build() -> Image.Image:
    validate()
    im = Image.new("RGBA", (W, H), TRANSPARENT)
    px = im.load()
    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            px[x, y] = COLOURS[ch] if ch in COLOURS else TRANSPARENT
    return im


def report(im: Image.Image) -> dict:
    px = im.load()
    counts = {}
    boundary = []
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if not a:
                continue
            key = "%02X%02X%02X" % (r, g, b)
            counts[key] = counts.get(key, 0) + 1
            edge = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= W or ny >= H or px[nx, ny][3] == 0:
                    edge = True
                    break
            if edge:
                boundary.append(key)
    darkest = min(counts, key=lambda h: sum(int(h[i:i + 2], 16) for i in (0, 2, 4)))
    on_dark = sum(1 for k in boundary if k == darkest)
    return {
        "colours": len(counts),
        "entries": counts,
        "drawn": sum(counts.values()),
        "boundary": len(boundary),
        "boundary_on_darkest": on_dark,
        "boundary_pct": round(100.0 * on_dark / max(1, len(boundary)), 1),
        "largest": max(counts, key=counts.get),
        "largest_count": max(counts.values()),
    }


def main(argv=None) -> int:
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(root, "output", "redraws", "spr_pp_ui_party.png"))
    ap.add_argument("--check", action="store_true", help="print the numbers, do not write")
    args = ap.parse_args(argv)

    im = build()
    info = report(im)
    print("grid 24x32, marks K W G 1")
    print("colours %d entries %s" % (info["colours"], info["entries"]))
    print("drawn %d of %d px, largest %s on %d px"
          % (info["drawn"], W * H, info["largest"], info["largest_count"]))
    print("outer boundary %d px, of which on the darkest entry %d (%.1f percent)"
          % (info["boundary"], info["boundary_on_darkest"], info["boundary_pct"]))
    if args.check:
        return 0
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    im.save(args.out)
    print("wrote %s, %d bytes" % (args.out, os.path.getsize(args.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
