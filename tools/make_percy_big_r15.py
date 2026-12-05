"""make_percy_big_r15.py: convert the judge accepted Percy big source into percy_big.

Source: knowledge/round2-2026-12-02/art/r15_percy_big_a.png, an ART-JOBS
edit job (r15-percy-big-a) redrawn from the accepted boss stance Percy crop
(percy_stance_crop.png). Both judges ACCEPTED it (judge-r15-percy-big-a).
Conversion reuses tools/make_r3_art.py build_battle_big with the Percy
per-figure palette (navy, ginger, gold, skin, white, black, steel grey),
the same method that wired morgan_navy_big and the boss stance. Output is
the 192x80 enemy sheet (3 frames of 64x80: idle0, idle1 bob, hit shifted)
at game/sprites_src/enemies/percy_big.png, mirrored to game/datafiles/art.

Usage:
    python tools/make_percy_big_r15.py
"""
import hashlib
import json
import os
import shutil
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
if os.path.join(ROOT, "tools") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "tools"))

SRC = os.path.join(ROOT, "knowledge", "round2-2026-12-02", "art", "r15_percy_big_a.png")
DST_DIR = os.path.join(ROOT, "game", "sprites_src", "enemies")
DST = os.path.join(DST_DIR, "percy_big.png")
SIDECAR = os.path.join(DST_DIR, "percy_big.json")
MIRROR = os.path.join(ROOT, "game", "datafiles", "art", "percy_big.png")

NOTE = ("Lieutenant Percy Skye, 23, Royal Navy: ginger beard and hair, navy "
        "uniform with white shirt and gold stripes, steel trident in one hand "
        "and flintlock pistol in the other. New art from the accepted boss "
        "stance Percy via ART-JOBS edit job r15-percy-big-a, converted with "
        "the per-figure palette method (tools/make_percy_big_r15.py).")


def main():
    import make_r3_art
    image = make_r3_art.read_concept(SRC)
    sheet = make_r3_art.build_battle_big(image, make_r3_art.PERCY_BOSS_PALETTE)
    beauty = make_r3_art.check_image(sheet)
    print("nes_check", beauty["ok"], "colours", beauty["colours"], sheet.size)
    if not beauty["ok"]:
        print("REFUSED: nes_check failed, nothing written")
        return 1
    sheet.save(DST)
    sidecar = {
        "name": "percy_big",
        "frame_w": 64,
        "frame_h": 80,
        "frames": 3,
        "fps": 2.0,
        "frame_names": ["idle0", "idle1", "hit"],
        "hit_frame": 2,
        "anchor": "bottom_centre",
        "palette_entries": [2, 8, 15, 40, 48, 54],
        "sprite": "percy",
        "note": NOTE,
    }
    with open(SIDECAR, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(sidecar, fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.makedirs(os.path.dirname(MIRROR), exist_ok=True)
    shutil.copy2(DST, MIRROR)
    digest = hashlib.sha256(open(DST, "rb").read()).hexdigest()
    mirror_digest = hashlib.sha256(open(MIRROR, "rb").read()).hexdigest()
    print("wrote", DST, sheet.size)
    print("sha256 source", digest)
    print("sha256 mirror", mirror_digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
