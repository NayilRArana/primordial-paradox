"""Phase N item 3 (2026-12-13): every battle sheet comes from the one pipeline (tools/ped_sprites_gen.py), or is on a frozen, shrinking list.
The same check runs inside tools/integration_build.py, so the build fails too."""
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_battle_provenance as cbp  # noqa: E402


def test_the_gate_is_clean_on_the_real_tree():
    assert cbp.problems() == []


def test_the_exempt_and_off_pipeline_lists_are_frozen_and_only_shrink():
    assert set(cbp.EXEMPT) == {"percy_big", "morgan_big", "morgan_navy_big", "morgan_pirate_big", "navy_sailor_big"}
    assert set(cbp.KNOWN_OFF_PIPELINE) <= {"police_army_squad_big", "police_army_sniper_big", "police_army_car_big", "police_army_tank_big"}
    assert all("Meta image" in v for v in cbp.KNOWN_OFF_PIPELINE.values())


def test_a_listed_sprite_that_is_really_on_the_pipeline_must_leave_the_list():
    for n in cbp.KNOWN_OFF_PIPELINE:
        assert not cbp.made_by_pipeline(n), n + " is on the pipeline now: remove it from KNOWN_OFF_PIPELINE"


def test_every_sheet_not_on_a_list_is_made_by_the_pipeline():
    for n in cbp.sheets():
        if n not in cbp.EXEMPT and n not in cbp.KNOWN_OFF_PIPELINE:
            assert cbp.made_by_pipeline(n), n


def test_the_gate_really_rejects_a_bad_sprite_in_a_temp_copy(tmp_path, monkeypatch):
    """A new hand made sheet (no pipeline note, no manifest entry) and a swapped sheet must both fail, on a copy of the sprites folder."""
    real = cbp.ENEMIES
    work = tmp_path / "enemies"
    shutil.copytree(real, work, ignore=shutil.ignore_patterns("*.bak*"))
    monkeypatch.setattr(cbp, "ENEMIES", work)
    assert cbp.problems(check_nes=False) == []
    shutil.copy(work / "percy_big.png", work / "newguy_big.png")                      # a new sheet nobody generated
    (work / "newguy_big.json").write_text(json.dumps({"name": "newguy_big", "note": "hand drawn"}), encoding="utf-8")
    p = cbp.problems(check_nes=False)
    assert any("newguy_big has no provenance entry" in x for x in p) and any("newguy_big was NOT made by" in x for x in p), p
    (work / "newguy_big.png").unlink()
    (work / "newguy_big.json").unlink()
    shutil.copy(work / "gull_big.png", work / "ped_busker_big.png")                   # a pipeline sheet swapped for another file
    assert any("ped_busker_big changed since its provenance" in x for x in cbp.problems(check_nes=False))
    shutil.copy(real / "ped_busker_big.png", work / "ped_busker_big.png")
    monkeypatch.setitem(cbp.KNOWN_OFF_PIPELINE, "police_army_tank_big", "test: pretend it is still hand drawn")
    side = work / "police_army_tank_big.json"                                         # a listed sprite that claims the pipeline
    d = json.loads(side.read_text(encoding="utf-8"))
    d["note"], d["palette_entries"] = "made by tools/ped_sprites_gen.py", [1]
    side.write_text(json.dumps(d), encoding="utf-8")
    assert any("remove it from KNOWN_OFF_PIPELINE" in x for x in cbp.problems(check_nes=False))


def test_integration_build_runs_the_gate_before_compiling():
    src = (ROOT / "tools/integration_build.py").read_text(encoding="utf-8")
    assert "check_battle_provenance.problems()" in src and src.index("check_battle_provenance.problems()") < src.index("run_command(gate_command())")
