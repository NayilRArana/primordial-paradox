"""Phase L 2026-12-13 item 4: Mollie's battle sheet is painted in the style of the other _big sheets, and her battle screen says SOLENT."""
import json
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
EN = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}


def frame(name, i):
    return Image.open(ROOT / "game/sprites_src/enemies" / (name + ".png")).convert("RGBA").crop((i * 64, 0, i * 64 + 64, 80))


def test_her_sheet_is_made_by_the_same_pipeline_as_the_other_big_sheets():
    for ref in ("ped_solent_student_big", "percy_big", "mollie_dunn_big"):
        assert Image.open(ROOT / "game/sprites_src/enemies" / (ref + ".png")).size == (192, 80)
    side = json.loads((ROOT / "game/sprites_src/enemies/mollie_dunn_big.json").read_text(encoding="utf-8"))
    assert "ped_sprites_gen" in side["note"] and side["palette_entries"] and side["hit_frame"] == 2
    ref = json.loads((ROOT / "game/sprites_src/enemies/ped_landlord_big.json").read_text(encoding="utf-8"))
    assert set(side) == set(ref)                                  # same sidecar shape the pipeline writes for the landlord
    assert "mollie_dunn" in (ROOT / "tools/ped_sprites_gen.py").read_text(encoding="utf-8")
    f0 = frame("mollie_dunn_big", 0)
    x0, y0, x1, y1 = f0.getbbox()
    assert y1 >= 76 and (y1 - y0) >= 55 and (x1 - x0) <= 56       # feet on the floor line, a tall figure
    assert len({p[:3] for p in f0.getdata() if p[3]}) <= 10


def test_the_battle_screen_says_solent_on_both_layouts():
    assert "title_line" not in EN["mollie_dunn"] and EN["mollie_dunn"]["name"] == "Mollie Solent"
    assert "function pp_battle_enemy_title(_battle)" in GML
    assert GML.count("pp_battle_enemy_title(_battle)") >= 3
    assert "string_upper(string(_e.title_line))" in GML
    assert not [k for k, r in EN.items() if "title_line" in r and k != "mollie_dunn"]
