"""Phase L 2026-12-13 item 4: Mollie's battle sheet is painted in the style of the other _big sheets, and her battle screen says SOLENT."""
import json
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
EN = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}


def frame(name, i):
    return Image.open(ROOT / "game/sprites_src/enemies" / (name + ".png")).convert("RGBA").crop((i * 64, 0, i * 64 + 64, 80))


def test_her_sheet_matches_the_other_big_sheets_in_size_colours_and_outline():
    for ref in ("ped_solent_student_big", "percy_big"):
        assert Image.open(ROOT / "game/sprites_src/enemies" / (ref + ".png")).size == (192, 80)
    f0 = frame("mollie_dunn_big", 0)
    cols = {p[:3] for p in f0.getdata() if p[3]}
    assert len(cols) <= 8, cols                                   # Percy uses 8
    assert (80, 48, 0) in cols                                    # the dark brown outline the Solent student wears
    x0, y0, x1, y1 = f0.getbbox()
    assert y1 >= 77 and (y1 - y0) >= 62 and (x1 - x0) <= 56      # feet on the floor line, a tall figure like the student (62 high)
    # a one pixel outline: every opaque pixel on the figure's edge is the outline colour (or white trim inside the figure)
    px = f0.load()
    for x in range(64):
        for y in range(80):
            if px[x, y][3] == 0:
                continue
            edge = any(not (0 <= x + dx < 64 and 0 <= y + dy < 80) or px[x + dx, y + dy][3] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                assert px[x, y][:3] == (80, 48, 0), (x, y, px[x, y])
    hit = frame("mollie_dunn_big", 2)
    assert {p[:3] for p in hit.getdata() if p[3]} == {(252, 252, 252), (80, 48, 0)}      # the flat white flash with the outline kept


def test_the_battle_screen_says_solent_on_both_layouts():
    assert EN["mollie_dunn"]["title_line"] == "Solent" and len(EN["mollie_dunn"]["title_line"]) <= 13
    assert "function pp_battle_enemy_title(_battle)" in GML
    assert GML.count("pp_battle_enemy_title(_battle)") >= 3
    assert "string_upper(string(_e.title_line))" in GML
    assert not [k for k, r in EN.items() if "title_line" in r and k != "mollie_dunn"]
