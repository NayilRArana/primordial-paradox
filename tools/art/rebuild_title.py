#!/usr/bin/env python3
"""rebuild_title.py: the one order that redraws the title and UI art.

Why this file exists (card t_a5e0d631)
--------------------------------------
The title and UI art is drawn by a dozen generators and then lifted by two passes (the scene palette
enforcement, then the band plan and the fade twins). Every one of those tools carries its own docstring
saying roughly where it belongs, and no file in the tree said the whole order, so "rebuild the art"
was folklore. Measured 2026-10-23 by code-review on HEAD b61c575: deleting the committed sheets and
rebuilding them by hand left 15 fade strips, 2 previews and 1 output frame different from the tree,
and three sheets (spr_pp_dither, spr_pp_dither25, spr_title_star) never came back at all, because the
generators that write them were not in anybody's list.

This file is that list, in order, with the reason the order is the order:

  1. the base generators, which draw strips from their own grids and tables. Order inside this group
     does not matter, except that title_logo_v2 and title_car_v2 come after make_title_ui and
     make_title_car, which still draw the v1 wordmark and the v1 car under the same names. The v2
     pair is what ships.
  2. make_title_cone_band_v3, the owner of spr_title_cone. It runs here because it repaints the cone
     sheet make_title_world draws: it is a redraw, not a derivative.
  3. pp_intro_art --stars-only, the owner of spr_title_star.
  4. scene_palette.py apply --scene title, the last pass. It repaints the sheets in its sprite list,
     rebuilds the flash strips from the repainted layers, applies the band plan, writes the frame
     preview, and lifts the fade twins from the bases as they are on disk RIGHT NOW. That last step
     is why nothing may write a base after this line: the fades are post-pass derivatives, and a
     base moved after them is a fade of a picture the game no longer draws (card t_cd6a0d24).

What is NOT here, and why:
  * output/nes_title_frame.png. No tool writes the committed bytes: `scene_palette.py frame` writes a
    background-only composite (8 colours, transparent rows) and the committed frame is the fully
    opaque 11 colour frame with sprites in it. knowledge/PALETTE-GATE-DECISIONS-2026-10-22.md section
    2 froze it and tools/check_* read it as a reading, not as art. It is an input, not an output.
  * output/env_ship_preview.png, output/render2_demo_preview.png, output/sfx_preview_3x.png: other
    cards' outputs that sit in the same folder.
  * tools/art/make_title_rows_v2.py and tools/art/make_title_cone_v2.py: they draw contact sheets
    under output/redraws from the shipped art. They read the tree, they do not author it.

Usage:
    python tools/art/rebuild_title.py                 rebuild the tree in place
    python tools/art/rebuild_title.py --root <dir>    rebuild a copy (that is what the test does)
    python tools/art/rebuild_title.py --list          print the order and exit

Exit codes:
    0  every command in the order succeeded
    1  one of them failed; the failing command and its output are printed
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# (argv tail, why it is at this point in the order). Every entry takes --root, which is not a convention:
# a generator without it cannot be rebuilt into a copy of the tree, and the check below depends on that.
ORDER = [
    (("tools/art/make_title_ui.py",), ("--no-scene-pass",),
     "the 8x8 font and the menu cursor, and nothing else. First, because make_title_world letters its signs "
     "with spr_pp_font8 and loads those glyphs at import time; the same file runs again at step 4 for the "
     "window and the UI preview"),
    (("tools/art/make_title_world.py",), (),
     "the seven layer strips, the flash sources, the sign, the cast props, the two previews, then its own "
     "scene pass"),
    (("tools/art/make_title_car.py",), (), "the v1 car and its preview, then its own scene pass"),
    (("tools/art/make_title_ui.py",), (),
     "the window scan and the UI preview, then the scene pass over the UI sheets"),
    (("tools/art/title_logo_v2.py",), (), "the shipped wordmark, over the v1 logo make_title_ui draws"),
    (("tools/art/title_car_v2.py",), (), "the shipped car, over the v1 car make_title_car draws"),
    (("tools/art/make_pp_window.py",), (), "the window sheet the dialogue box reads, plus nes_ui_preview.png"),
    (("tools/art/make_ui_nes.py",), (), "the three UI screens and the five UI sheets"),
    (("tools/art/make_pp_dither.py",), (), "spr_pp_dither, the 50 percent dim mask"),
    (("tools/art/make_storm_art.py",), (), "spr_pp_dither25, the 25 percent storm mask"),
    (("tools/art/make_title_cone_band_v3.py",), (), "spr_title_cone, redrawn with its band falloff"),
    (("tools/pp_intro_art.py",), ("--stars-only",), "spr_title_star, the intro twinkle"),
    (("tools/art/scene_palette.py",), ("apply", "--scene", "title"),
     "the last pass: enforcement, flash strips, band plan, frame preview, fade twins"),
]


def command(entry, root, tools):
    script, extra, _why = entry
    return [sys.executable, os.path.join(tools, *script)] + list(extra) + ["--root", root]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="rebuild the title and UI art in the one documented order")
    parser.add_argument("--root", default=ROOT, help="repository root to draw into (default: this checkout)")
    parser.add_argument("--tools", default=None,
                        help="directory the generators are read from (default: <root>). A test that rebuilds a "
                             "temp copy of the art passes this checkout's tools with --root <temp>, the way "
                             "tests/test_title_art_v2.py runs its two generators")
    parser.add_argument("--list", action="store_true", help="print the order and exit")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.root)
    tools = os.path.abspath(args.tools) if args.tools else root

    if args.list:
        for index, entry in enumerate(ORDER, 1):
            print("%2d. %-52s %s" % (index, " ".join(entry[0] + entry[1]), entry[2]))
        return 0

    for index, entry in enumerate(ORDER, 1):
        cmd = command(entry, root, tools)
        print("[%2d/%d] %s" % (index, len(ORDER), " ".join(entry[0] + entry[1])))
        result = subprocess.run(cmd, cwd=root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if result.returncode != 0:
            print("  FAILED: %s" % entry[2])
            print(result.stdout[-4000:])
            print(result.stderr[-4000:])
            return 1
    print("rebuild_title: %d commands, all exit 0" % len(ORDER))
    return 0


if __name__ == "__main__":
    sys.exit(main())
