#!/usr/bin/env python3
"""Regenerate game/sprites_src/chars/zander_battle.png in the new full colour style.

The shipped sheet is the old party triple (body $21 and accent $31, both blue), so skin, hair and cloth
all read as one flat cyan. This draws Zander through tools/art/make_characters.py's own battle_frame
code path (the same parts, poses and tile solver the other battle sheets use) with his full colour map
(skin, blond hair, light blue bomber, white accent), instead of the three role map. Output stays
168x32, 7 frames of 24x32, NES checked by the repo's own checker. Percy's redrawn sheet is the
precedent: four opaque colours, no triple.

Run: .venv/Scripts/python.exe tools/make_zander_battle_r9.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))

import make_characters as mc

def main():
    spec = [row for row in mc.character_specs() if row["name"] == "zander"][0]
    hexes = mc.code_map(spec)
    frames = mc.battle_sheet(spec, False)
    image = mc.sheet_image(frames, hexes, mc.BATTLE_W, mc.BATTLE_H)
    image, tiles_changed, recoloured = mc.solve_tiles(image)
    mc.check_with_nes_check(image, "zander_battle")
    out_dir = os.path.join(ROOT, "game", "sprites_src", "chars")
    notes = []
    png_path, meta = mc.write_sheet(out_dir, "zander_battle", image, mc.BATTLE_W, mc.BATTLE_H, mc.BATTLE_FPS, notes)
    print("wrote", png_path, image.size, "frames", meta["frames"],
          "tiles_changed", tiles_changed, "recoloured", recoloured)
    opaque = sorted({px[:3] for px in image.convert("RGBA").getdata() if px[3]})
    print("opaque colours", len(opaque), opaque)
    warm = [c for c in opaque if c[0] > c[2]]
    print("warm colours", len(warm), warm)

if __name__ == "__main__":
    main()
