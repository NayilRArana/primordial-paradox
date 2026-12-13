"""PLAYTEST BATCH 2026-12-13 Phase C: the petty officer is no longer a storm enemy; four monsters remain."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))

def test_no_officer_encounter_marker_or_sprite():
    ids = [e["id"] for e in load("data/encounters/all.json")["encounters"]]
    assert "quay_officer" not in ids
    assert "quay_officer" not in (ROOT / "data/maps/all.json").read_text(encoding="utf-8")
    assert "quay_officer" not in (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
    assert (ROOT / "data/encounters/all.json").read_bytes() == (ROOT / "game/datafiles/encounters/all.json").read_bytes()
    assert (ROOT / "data/maps/all.json").read_bytes() == (ROOT / "game/datafiles/maps/all.json").read_bytes()

def test_four_monsters_remain():
    mon = [e["id"] for e in load("data/encounters/all.json")["encounters"] if e.get("tier") == "monster"]
    assert mon == ["quay_gull", "quay_rats", "quay_knot", "quay_wave"]

def test_old_save_flags_still_validate():
    flags = load("data/flags.json")["flags"]
    assert "kill_quay_officer" in flags and "dealt_quay_officer" in flags   # an old save may carry them; they just count nothing

def test_objectives_page_reads_as_a_list():
    p = (ROOT / "game/scripts/pp_pause_menu/pp_pause_menu.gml").read_text(encoding="utf-8")
    assert "NEXT: Morgan, at the gate." in p and "SIDE: MASTER BOLT" in p and "_arrow_used" in p
