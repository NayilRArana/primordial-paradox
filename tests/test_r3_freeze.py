"""R3 freeze checks (2026-12-02). Pins the pause HEAT row inside the frame and the halls strip as wall."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAUSE = ROOT / "game/scripts/pp_pause_menu/pp_pause_menu.gml"


def test_pause_heat_row_is_at_least_one_font_row_from_the_top():
    src = PAUSE.read_text(errors="ignore")
    # Font is 8 px tall (pp_font.gml sheet is 8x8, pp_font_draw advances 8). The HEAT draw y must be >= 8.
    match = re.search(r'"HEAT "\s*\+[^,]+,\s*28\)\s*,\s*16\s*,\s*(\d+)', src)
    assert match, "HEAT draw not found in pp_pause_menu_draw"
    y = int(match.group(1))
    assert y >= 8, "HEAT draw y=%d is less than the 8 px font height, so the text sits clipped at the top edge" % y
    # MERCY follows HEAT one row below at the same size, also inside the frame.
    mercy = re.search(r'"MERCY "\s*\+[^,]+,\s*28\)\s*,\s*16\s*,\s*(\d+)', src)
    assert mercy and int(mercy.group(1)) == y + 8, "MERCY row is not one font row below HEAT: %r" % (mercy.group(1) if mercy else None)


def test_halls_strip_is_wall_with_no_unreachable_floor():
    data = json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8"))
    halls = next(m for m in data["maps"] if m["id"] == "halls_car_park")
    assert halls["width"] == 32 and halls["height"] == 24
    assert len(halls["tiles"]) == 24 and len(halls["tiles"][0]) == 32
    legend = halls["tile_legend"]
    for y in range(10, 14):
        assert legend[halls["tiles"][y][0]] == "wall", ((0, y), halls["tiles"][y][0])
        assert halls["collision"][y][0] == "1", ((0, y), halls["collision"][y][0])
