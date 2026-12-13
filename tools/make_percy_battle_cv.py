#!/usr/bin/env python3
"""Percy's PARTY battle sheet in Zander's Castlevania style (Nayil laptop playtest, 2026-12-12).

Zander's accepted sheet is the CVv9 sheet from art/make_cv_sprites_v9.py (sha pinned in
tests/test_r12_invisible_wall_and_zander.py). The model drawn R15 Percy sheet (tools/make_percy_battle_r15.py) had
8 colours, a different pixel density and a different outline treatment, so he did not look like the same game as Zander.
This script builds Percy from the SAME templates: the shared CV1 head, the same stride and leg rows, the same 24x32 slot,
seven frames (idle, idle, step, step, idle, idle, down), the same one pixel outline (role 1), two shading steps
(role 2 body, role 3 accent), faces right, and the same 3 colours per 8x8 tile rule. Percy keeps his own rigid rectangular
torso with wide epaulettes and the planted trident of the v9 generator.

Palette: the reserved Percy hero triple of data/scene_palettes.json ($0F black, $12 blue, $28 gold), three colours like
Zander's three blues. Black is the outline and his dark beard, blue the navy uniform, gold the skin, epaulette, buttons and
the trident.

Deterministic: python tools/make_percy_battle_cv.py [--out PATH]. Writes game/sprites_src/chars/percy_battle.png.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "art" / "make_cv_sprites_v9.py"
DST = ROOT / "game" / "sprites_src" / "chars" / "percy_battle.png"

BLACK = (0, 0, 0)
BLUE = (0, 88, 248)
GOLD = (248, 184, 0)


def load_cv():
    spec = importlib.util.spec_from_file_location("make_cv_sprites_v9", SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(cv):
    info = dict(cv.CHARACTERS["percy"])
    # three roles only: 1 outline (also the dark beard), 2 uniform, 3 accent. The v9 generator's skin, gold and ginger roles
    # fold onto the accent and outline so the sheet carries Zander's three colour count.
    colors = {1: BLACK, 2: BLUE, 3: GOLD, 4: GOLD, 5: BLACK}
    grid = cv.build_grid(info["body"], info["head_mods"], info)
    grid = cv.add_trident(grid)
    return cv.enforce_tiles(cv.make_strip(grid, colors))


def main():
    out = DST
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    cv = load_cv()
    strip = build(cv)
    out.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out)
    print("wrote", out, strip.size)


if __name__ == "__main__":
    main()
