"""Every enemy a fight can start must resolve to a registered battle sheet (2026-12-01, card NPCSPR).

The battle looks the sheet up by name: the row's own battle_sprite, else the enemy id plus the layout suffix ("_big",
data/ui_layouts.json battle_b.enemy.suffix). A name the art index does not hold draws a flat block, so this test pins
the whole chain: encounter -> enemy row -> source sheet on disk -> sidecar -> entry in title_manifest.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENEMIES = json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]
ENCOUNTERS = json.loads((ROOT / "data/encounters/all.json").read_text(encoding="utf-8"))["encounters"]
SUFFIX = json.loads((ROOT / "data/ui_layouts.json").read_text(encoding="utf-8"))["battle_b"]["enemy"]["suffix"]
INDEX = {a["name"]: a for a in json.loads((ROOT / "game/datafiles/art/title_manifest.json").read_text(encoding="utf-8"))["animations"]}


def sheet_name(row):
    return row.get("battle_sprite") or (row["id"] + SUFFIX)


def test_every_encounter_enemy_has_a_row():
    ids = {e["id"] for e in ENEMIES}
    for enc in ENCOUNTERS:
        for eid in enc["enemies"]:
            assert eid in ids, "%s names enemy %s with no row" % (enc["id"], eid)


def test_every_enemy_row_resolves_to_a_registered_sheet():
    for row in ENEMIES:
        name = sheet_name(row)
        assert (ROOT / "game/sprites_src/enemies" / (name + ".png")).exists(), "%s: no source sheet %s" % (row["id"], name)
        assert (ROOT / "game/sprites_src/enemies" / (name + ".json")).exists(), "%s: no sidecar %s" % (row["id"], name)
        assert name in INDEX, "%s: %s is not in title_manifest.json (run tools/sync_art.py)" % (row["id"], name)
        assert (ROOT / "game/datafiles/art" / (name + ".png")).exists(), "%s: %s not mirrored into datafiles" % (row["id"], name)
        info = INDEX[name]
        assert info["frames"] == 3 and (info["frame_w"], info["frame_h"]) == (64, 80), "%s: %s wrong shape" % (row["id"], name)
