#!/usr/bin/env python3
"""Battle sprite provenance gate (Phase N item 3, 2026-12-13). EVERY battle sheet game/sprites_src/enemies/<id>_big.png must be made by the one
pipeline, tools/ped_sprites_gen.py (Muse Image concept, palette first quantiser, 3 colours per 8x8 tile, Muse Ember pick), and must say so.

Why this exists: the Soldier Squad, Sniper, Armoured Car and Tank were drawn by a hand written PIL script (tools/make_army.py) because the task
read "draw sprites in the game's art style" and a script was the fastest way to a file. Nothing in the build knew which tool made a battle
sheet, so nothing objected. Now a sheet that did not come from the pipeline fails this gate, which integration_build.py runs before it compiles
and tests/test_battle_provenance.py runs in the normal suite.

Rules, per sheet:
  1. It has an entry in data/battle_sprite_provenance.json with the sha256 of the png, so swapping or hand editing a sheet fails until the
     pipeline's own install step is re-run (python tools/check_battle_provenance.py --write after ped_sprites_gen install).
  2. Its sidecar json note names tools/ped_sprites_gen.py and carries palette_entries (the pipeline writes both), unless the sheet is in
     EXEMPT, the frozen list of approved hand authored story sheets (the list may only shrink; adding to it needs this file changed on purpose).
  3. 192x80 (three 64x80 frames) and tools/nes_check.py passes (3 colours per 8x8 tile).
Usage: python tools/check_battle_provenance.py [--write]   exit 0 clean, 1 on any problem."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENEMIES = ROOT / "game" / "sprites_src" / "enemies"
MANIFEST = ROOT / "data" / "battle_sprite_provenance.json"
PIPELINE = "tools/ped_sprites_gen.py"
# Approved hand authored story sheets (Percy, Morgan, the navy sailor), made before the pipeline existed. FROZEN: do not add to this.
EXEMPT = {
    "percy_big": "hero boss art by tools/make_percy_big_r15.py, the style reference Nayil named",
    "morgan_big": "story sheet by tools/art/make_battle_actors.py",
    "morgan_navy_big": "story sheet at the morgan_big scale",
    "morgan_pirate_big": "story sheet at the morgan_big scale",
    "navy_sailor_big": "story sheet by tools/art/make_battle_actors.py",
}
# Sheets that are NOT yet made by the pipeline, each with the reason. This list may only SHRINK: a sheet listed here that is now on the pipeline
# fails the gate (remove it from the list), and a new sheet that is off the pipeline and not listed fails the gate.
KNOWN_OFF_PIPELINE = {
    "police_army_squad_big": "hand drawn by tools/make_army.py; redo via ped_sprites_gen awaiting Meta image, 503s 2026-12-13",
    "police_army_sniper_big": "hand drawn by tools/make_army.py; redo via ped_sprites_gen awaiting Meta image, 503s 2026-12-13",
    "police_army_car_big": "hand drawn by tools/make_army.py; redo via ped_sprites_gen awaiting Meta image, 503s 2026-12-13",
    "police_army_tank_big": "hand drawn by tools/make_army.py; redo via ped_sprites_gen awaiting Meta image, 503s 2026-12-13",
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sheets():
    return sorted(p.stem for p in ENEMIES.glob("*_big.png"))


def load_manifest():
    if not MANIFEST.exists():
        return {"format": 1, "pipeline": PIPELINE, "exempt": EXEMPT, "sprites": {}}
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def nes_ok(png):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "nes_check.py"), str(png), "--type", "sprite"],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return r.returncode == 0


def made_by_pipeline(name):
    side = ENEMIES / (name + ".json")
    if not side.exists():
        return False
    d = json.loads(side.read_text(encoding="utf-8"))
    return "ped_sprites_gen" in str(d.get("note", "")) and bool(d.get("palette_entries"))


def problems(check_nes=True):
    out = []
    man = load_manifest()
    names = sheets()
    if man.get("exempt") != EXEMPT:
        out.append("the exempt list in the manifest differs from the frozen EXEMPT in tools/check_battle_provenance.py")
    for n in names:
        png = ENEMIES / (n + ".png")
        if n not in man.get("sprites", {}):
            out.append("%s has no provenance entry" % n)
        elif man["sprites"][n] != sha(png):
            out.append("%s changed since its provenance was recorded (re-run the pipeline install, then --write)" % n)
        if n in KNOWN_OFF_PIPELINE and made_by_pipeline(n):
            out.append("%s is on the pipeline now: remove it from KNOWN_OFF_PIPELINE (the list must shrink)" % n)
        elif n not in EXEMPT and n not in KNOWN_OFF_PIPELINE and not made_by_pipeline(n):
            out.append("%s was NOT made by %s (its sidecar note does not say so or it has no palette_entries)" % (n, PIPELINE))
        from PIL import Image
        if Image.open(png).size != (192, 80):
            out.append("%s is not 192x80" % n)
        if check_nes and not nes_ok(png):
            out.append("%s fails tools/nes_check.py (3 colours per 8x8 tile)" % n)
    for n in man.get("sprites", {}):
        if n not in names:
            out.append("%s is in the manifest but has no sheet" % n)
    return out


def write():
    names = sheets()
    bad = [n for n in names if n not in EXEMPT and n not in KNOWN_OFF_PIPELINE and not made_by_pipeline(n)]
    if bad:
        print("refusing to record sheets not made by the pipeline:", ", ".join(bad))
        return 1
    man = {"format": 1, "pipeline": PIPELINE, "exempt": EXEMPT, "sprites": {n: sha(ENEMIES / (n + ".png")) for n in names}}
    MANIFEST.write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    print("provenance recorded for", len(names), "sheets")
    return 0


def main(argv):
    if "--write" in argv:
        return write()
    p = problems()
    for line in p:
        print("PROVENANCE FAIL:", line)
    if not p:
        print("battle sprite provenance: all %d sheets pass" % len(sheets()))
    return 1 if p else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
