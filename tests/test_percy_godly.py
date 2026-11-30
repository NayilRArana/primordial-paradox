"""Percy's spectacle pass (2026-11-30, spec 18 section 10): mercy bands exist and are bounded, every big attack is
announced by a drawn telegraph before it can hurt, the sprites exist at the hazard's size, and the top band is still
fair (peak at most 4 and a zero hit path). Data and source reads only; no engine."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_data  # noqa: E402

PATTERNS = {p["id"]: p for p in json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]}
ENEMIES = {e["id"]: e for e in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}
ART = {a["name"]: a for a in json.loads((ROOT / "game/datafiles/art/title_manifest.json").read_text(encoding="utf-8"))["animations"]}
PERCY = ["percy_rain", "percy_wall", "percy_fan"]
ANNOUNCED = ("spr_pp_bul_tsunami", "spr_pp_bul_bolt_spin", "spr_pp_bul_trident_spin")


def test_percy_has_three_bounded_mercy_bands():
    bands = ENEMIES["percy"]["mercy_bands"]
    assert [b["min"] for b in bands] == [0, 34, 67]
    mults = [b["speed_mult"] for b in bands]
    assert mults[0] == 1.0 and mults == sorted(mults) and max(mults) <= check_data.MERCY_SPEED_MAX == 1.3
    assert [b["fx_power"] for b in bands] == [1, 2, 3]


def test_every_percy_pattern_names_itself_per_band_and_sets_a_tint():
    for pid in PERCY:
        fxs = PATTERNS[pid]["fx"]
        names = [f for f in fxs if f["kind"] == "name"]
        assert len(names) == 1 and len(names[0]["alt"]) == 2, pid
        assert len({names[0]["text"], *names[0]["alt"]}) == 3, "the three bands read three different names"
        assert any(f["kind"] == "tint" for f in fxs), pid
    assert [f["power"] for f in PATTERNS["percy_wall"]["fx"] if f["kind"] == "tint"] == [1]
    assert [f["power"] for f in PATTERNS["percy_fan"]["fx"] if f["kind"] == "tint"] == [2]


def test_big_attacks_are_announced_by_a_drawn_telegraph():
    for pid in PERCY:
        tells = [f for f in PATTERNS[pid]["fx"] if f["kind"] in ("lane", "column", "ring")]
        for frame in PATTERNS[pid]["frames"]:
            if frame.get("sprite") not in ANNOUNCED:
                continue
            ends = [t["at"] + t["dur"] for t in tells if t.get("min_band", 0) <= frame.get("min_band", 0)]
            assert any(frame["at"] - 40 <= e <= frame["at"] + 2 for e in ends), (pid, frame["at"], frame["sprite"])
            assert all(t["dur"] >= 30 for t in tells), "a telegraph is on screen for 30 steps"


def test_sprites_exist_at_the_hazard_size():
    for pid in PERCY:
        for frame in PATTERNS[pid]["frames"]:
            art = ART[frame["sprite"]]
            assert art["frame_w"] == frame["size"], (pid, frame["sprite"])


def test_band_groups_and_speed_are_bounded_and_the_top_band_is_fair():
    for pid in PERCY:
        pattern = PATTERNS[pid]
        assert any(f.get("min_band") for f in pattern["frames"]), "higher mercy adds groups: " + pid
        for band, mult in ((0, 1.0), (1, 1.15), (2, 1.3)):
            q = check_data.apply_band(pattern, band, mult)
            assert max(f["speed"] for f in q["frames"]) <= 4.0
            result = check_data.simulate(q)
            assert result["peak"] <= pattern["max_concurrent"] <= 4 and result["exclusion_violations"] == 0 and result["finished"]
    import sim_attack_fairness as sim
    for pid in PERCY:
        q = check_data.apply_band(PATTERNS[pid], 2, 1.3)
        sim.INSET = 0
        assert all(sim.analyse(q, s)["survives"] for s in range(1, 5)), pid
    sim.INSET = 2


def test_engine_reads_bands_and_draws_effects():
    director = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
    arena = (ROOT / "game/scripts/pp_dodge_arena/pp_dodge_arena.gml").read_text(encoding="utf-8")
    recipe = (ROOT / "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml").read_text(encoding="utf-8")
    assert "function pp_battle_mercy_intensity" in director and "pp_battle_mercy_intensity(_battle))" in director
    assert "function pp_arena_fx_step" in arena and "function pp_arena_draw_back" in arena
    assert "min_band" in recipe and "min(4.0, _ev.speed * _emitter.speed_mult)" in recipe
