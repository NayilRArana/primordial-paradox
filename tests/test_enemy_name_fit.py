"""Every enemy display name must fit inside the battle plate (2026-12-01, card NPCSPR).

The plate is battle_b.plate.w tiles wide; the window frame takes one 8 px tile each side and the font is 8 px per glyph,
so a name may be (w - 2) characters. A longer name spills over the frame."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENEMIES = json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]
PLATE_W = json.loads((ROOT / "data/ui_layouts.json").read_text(encoding="utf-8"))["battle_b"]["plate"]["w"]


def test_every_enemy_name_fits_the_plate():
    limit = PLATE_W - 2
    over = [(e["id"], e["name"], len(e["name"])) for e in ENEMIES if len(e["name"]) > limit]
    assert not over, "names longer than %d glyphs: %s" % (limit, over)
