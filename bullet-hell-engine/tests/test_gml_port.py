"""The GML port in gamemaker/ against the Python engine. The .gml files themselves are run, by tests/run_gml.js."""

import json
import os
import re
import shutil
import subprocess

import pytest

import gml_reference
from bhe import arena as ar
from bhe import fixed as fx
from bhe import recipe, vectors
from gamemaker import fix_aim, install
from helpers import CHECK, ENGINE, GAME, GAME_PATTERNS, M1, engine_only

PROJECT = ENGINE / "gamemaker"
needs_node = pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed, so the GML cannot be run here")


def run_gml(path, *mode, **env):
    done = subprocess.run([shutil.which("node"), str(ENGINE / "tests" / "run_gml.js"), str(path), *mode],
                          capture_output=True, text=True, env={**os.environ, **env})
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def all_recipes():
    return [raw for path in (M1, CHECK, GAME_PATTERNS) if path.exists() for raw in recipe.read_file(path).values()]


def test_vectors_file_is_current():
    assert vectors.OUT.read_text(encoding="utf-8") == vectors.text(), "run: python3 -m bhe vectors"


@needs_node
def test_port_matches_every_step_of_every_pattern(tmp_path):
    raws = all_recipes()
    data = vectors.build(raws, (*range(1, 9), 2 ** 31, 2 ** 32 - 1))
    out = tmp_path / "v.json"
    out.write_text(vectors.dumps(data), encoding="utf-8")
    got = run_gml(out)
    print(f"{len(raws)} patterns, {got['runs']} runs, {got['steps']} step hashes")
    assert got["wrong"] == []
    assert got["runs"] == 11 * len(raws) + 4 * sum(1 for r in raws if r["id"] in vectors.POWER_RUN_IDS) \
        and got["steps"] == sum(len(r["hashes"]) for r in data["runs"])


@needs_node
def test_the_check_reports_what_is_wrong(tmp_path):
    data = json.loads(vectors.OUT.read_text(encoding="utf-8"))
    data["runs"] = data["runs"][:4]
    data["runs"][0]["hashes"][99] = "0" * 16
    data["runs"][1]["inputs"][-1][1] -= 1
    data["runs"][2]["pattern"] = "nothing"
    out = tmp_path / "v.json"
    out.write_text(json.dumps(data), encoding="utf-8")
    wrong = run_gml(out)["wrong"]
    assert len(wrong) == 3
    assert "step 100 expected 0000000000000000" in wrong[0]
    assert "still running" in wrong[1] and "no such pattern" in wrong[2]
    assert run_gml(out, "object")["verdict"].startswith("BHE RESULT: FAIL, 1 of 4")


@needs_node
def test_the_check_object_runs_draws_plays_and_closes(tmp_path):
    got = run_gml(vectors.OUT, "object")
    data_r = json.loads(vectors.OUT.read_text(encoding="utf-8"))
    steps = sum(len(r["hashes"]) for r in data_r["runs"])
    assert got["verdict"] == f"BHE RESULT: PASS, {len(data_r['runs'])} of {len(data_r['runs'])} runs, {steps} step hashes"
    assert got["closed"] and got["drawn"]["rectangle"] > 1000
    first, again, tabbed, played, restarted, _ = got["seen"]
    assert first["id"] == again["id"] == "m1_aimed" and first["ended"]
    assert first["x"] == ar.MARKER_MAX_X and played["x"] == ar.X1       # the keys held the marker to each wall
    assert tabbed["id"] == "m1_spread" and restarted["tick"] == 1
    auto = run_gml(vectors.OUT, "object", BHE_AUTOCLOSE="1")
    assert auto["closed"] and auto["seen"] == []
    missing = run_gml(tmp_path / "none.json", "object")
    assert "FAIL, bhe_vectors.json is missing" in missing["verdict"] and missing["closed"]


def test_macros_equal_the_python_constants():
    text = (PROJECT / "scripts/pp_bhe/pp_bhe.gml").read_text(encoding="utf-8")
    got = {k: int(v) for k, v in re.findall(r"^#macro PP_BHE_(\w+) (\d+)$", text, re.M)}
    px = fx.PX
    assert got == {
        "PX": px, "SUB": fx.SUB, "VEL_PX": fx.VEL_PX, "DEG": fx.DEG, "SPEED_PX": fx.SPEED_PX,
        "WOBBLE_TURN": fx.WOBBLE_TURN, "FULL_RATE": ar.FULL_RATE, "VEL_DIV": ar.VEL_DIV, "SWING_DIV": ar.SWING_DIV, "TRIG_ONE": fx.TRIG_ONE, "PI_TRIG": fx.PI_TRIG,
        "RNG_MOD": fx.RNG_MOD, "X1": ar.X1, "Y1": ar.Y1, "X2": ar.X2, "Y2": ar.Y2, "CX": ar.CX, "CY": ar.CY,
        "MARKER_SIZE": ar.MARKER_SIZE * px, "MARKER_HALF": ar.MARKER_HALF, "INSET": ar.HITBOX_INSET * px,
        "EXCLUSION": ar.EXCLUSION, "HALF_UNIT": ar.HALF_UNIT, "STRAIGHT": ar.STRAIGHT, "DIAGONAL": ar.DIAGONAL,
        "WARN_STEPS": ar.WARN_STEPS, "INVULN_STEPS": ar.INVULN_STEPS, "OUTSIDE_STEPS": ar.OUTSIDE_STEPS,
        "CAP_STEPS": ar.CAP_STEPS, "LEFT": ar.LEFT, "RIGHT": ar.RIGHT, "UP": ar.UP, "DOWN": ar.DOWN,
        "COORD_HERE": 1 << 29, "COORD_PLAYER": 1 << 30,
        "FLASH_SPEED": ar.FLASH_VEL_STRAIGHT, "FLASH_DIAGONAL": ar.FLASH_VEL_DIAGONAL,
        "MODE_FREE": ar.MODE_FREE, "MODE_GUARD": ar.MODE_GUARD, "MODE_LINES": ar.MODE_LINES,
        "POWER_MAX": 180, "POWER_KEY": ar.KEY,
        "POWER_RATE_FLASH": ar.POWER_RATES[1], "POWER_RATE_TIDE": ar.POWER_RATES[2],
        "POWER_RATE_HELM": ar.POWER_RATES[3], "POWER_RATE_SLOW": ar.POWER_RATES[4],
        "GLIDE_STEPS": ar.GLIDE_STEPS, "HOP_STEPS": ar.HOP_STEPS,
        "TIDE_HOME": ar.TIDE_VEL_START, "TIDE_TARGET": ar.TIDE_VEL_TARGET,
        "TIDE_HOME_DIAGONAL": 162194, "TIDE_DIAGONAL": 127438}


def test_project_files_all_point_at_something():
    yyp = json.loads((PROJECT / "BulletEngineCheck.yyp").read_text(encoding="utf-8"))
    listed = {r["id"]["path"] for r in yyp["resources"]}
    found = {p.relative_to(PROJECT).as_posix() for kind in ("scripts", "objects", "rooms")
             for p in (PROJECT / kind).rglob("*.yy")}
    assert listed == found
    folders = {f["folderPath"] for f in yyp["Folders"]}
    for path in listed:
        data = json.loads((PROJECT / path).read_text(encoding="utf-8"))
        assert data["name"] == data["%Name"] == path.split("/")[1] and data["parent"]["path"] in folders
    for inc in yyp["IncludedFiles"]:
        assert (PROJECT / inc["filePath"] / inc["name"]).exists()
    events = json.loads((PROJECT / "objects/obj_bhe_check/obj_bhe_check.yy").read_text(encoding="utf-8"))["eventList"]
    names = {0: "Create", 3: "Step", 8: "Draw", 12: "CleanUp"}
    assert {f"{names[e['eventType']]}_{e['eventNum']}.gml" for e in events} == {
        p.name for p in (PROJECT / "objects/obj_bhe_check").glob("*.gml")}


needs_game = pytest.mark.skipif(not (GAME / "game/scripts/pp_dodge_arena").exists(),
                                reason="the parent game checkout is not here")


def copy_of_game(tmp_path):
    """The files gamemaker/fix_aim.py and the arena need, copied out of the game so a test can change them."""
    root = tmp_path / "game_copy"
    for name in ("pp_config", "pp_rng", "pp_dodge_recipe", "pp_dodge_arena"):
        shutil.copytree(GAME / "game/scripts" / name, root / "game/scripts" / name)
    (root / "tools").mkdir()
    for name in ("check_data.py", "sim_attack_fairness.py"):
        shutil.copy(GAME / "tools" / name, root / "tools")
    return root


@needs_game
def test_fix_aim_changes_three_files_once_and_keeps_line_endings(tmp_path):
    root = copy_of_game(tmp_path)
    if not fix_aim.fix(root, write=False):
        pytest.skip("this checkout already has the fix")
    gml = root / "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml"
    gml.write_bytes(gml.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    before = gml.read_bytes()
    assert sorted(fix_aim.fix(root, write=False)) == sorted(fix_aim.EDITS) and gml.read_bytes() == before
    assert sorted(fix_aim.fix(root)) == sorted(fix_aim.EDITS)
    after = gml.read_bytes()
    assert after.count(b"\r\n") == after.count(b"\n") == before.count(b"\n") + 2
    assert fix_aim.fix(root) == [] and gml.read_bytes() == after


@needs_game
def test_fix_aim_writes_nothing_when_any_file_is_not_as_expected(tmp_path):
    root = copy_of_game(tmp_path)
    if not fix_aim.fix(root, write=False):
        pytest.skip("this checkout already has the fix")
    sim = root / "tools/sim_attack_fairness.py"
    sim.write_text(sim.read_text(encoding="utf-8").replace("d = cd.point_direction(px, py, mx, my)", "d = 0"), encoding="utf-8")
    gml = root / "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml"
    before = gml.read_bytes()
    with pytest.raises(fix_aim.FixError, match="sim_attack_fairness"):
        fix_aim.fix(root)
    assert gml.read_bytes() == before


@needs_node
@needs_game
@pytest.mark.parametrize("aim_fixed", [False, True], ids=["as shipped", "with fix_aim"])
def test_the_float_reference_is_the_shipped_gml(tmp_path, monkeypatch, aim_fixed):
    """gml_reference.py is a transcription, so it is held to the game's real pp_dodge_arena.gml, run as it is."""
    root = copy_of_game(tmp_path)
    if aim_fixed:
        fix_aim.fix(root)
    elif not fix_aim.fix(root, write=False):
        pytest.skip("this checkout already has the fix")
    monkeypatch.setattr(gml_reference, "EPS", 0)        # Node has no comparison epsilon, so neither side uses one here
    raws = [r for r in all_recipes() if not engine_only(r)]   # the shipped GML implements no engine-only fields
    data = vectors.build(raws, range(1, 7))
    out = tmp_path / "v.json"
    out.write_text(vectors.dumps(data), encoding="utf-8")
    done = subprocess.run([shutil.which("node"), str(ENGINE / "tests" / "run_gml.js"), str(out), "shipped",
                           str(root / "game/scripts")],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    steps = 0
    lines = done.stdout.splitlines()
    assert len(lines) == len(data["runs"])
    for run, line in zip(data["runs"], lines):
        ref = gml_reference.Reference(next(r for r in raws if r["id"] == run["pattern"]), run["seed"],
                                      aim_fixed, run["band"], run["speed_mult"])
        told = [(m, *rate) for m, n, *rate in run["inputs"] for _ in range(n)]
        for (mask, *rate), (hit, ended, x, y, hazards) in zip(told, json.loads(line), strict=True):
            got = ref.step(mask & 1, mask >> 1 & 1, mask >> 2 & 1, mask >> 3 & 1, *(v / 65536 for v in rate))
            where = (run["pattern"], run["seed"], ref.tick)
            assert (got, ref.ended) == (bool(hit), bool(ended)), where
            assert abs(ref.mx - x) < 1e-9 and abs(ref.my - y) < 1e-9, where
            assert [(h[5], h[7]) for h in ref.hz] == [(h[2], h[3]) for h in hazards], where
            for a, b in zip(ref.hz, hazards):
                assert max(abs(p - q) for p, q in zip((a[0], a[1], *ref.place(a)), (b[0], b[1], b[4], b[5]))) < 1e-8, where
            steps += 1
    print(f"shipped GML: {len(lines)} runs, {steps} steps")


@needs_game
def test_install_and_remove(tmp_path):
    root = copy_of_game(tmp_path)
    (root / "knowledge").mkdir()
    for name in ("PROVENANCE.md", "CLEANROOM-REVIEW.md"):
        shutil.copy(GAME / "knowledge" / name, root / "knowledge")
    install.install(root, remove=True)          # in case this checkout has it already
    fix_aim.fix(root)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert install.install(root, write=False) and {p: p.read_bytes() for p in before} == before
    install.install(root)
    arena = (root / install.ARENA).read_text(encoding="utf-8")
    assert "function pp_arena_new_float(" in arena and "function pp_arena_new(" not in arena
    for name, source in install.SCRIPTS.items():
        assert (root / f"game/scripts/{name}/{name}.gml").read_text(encoding="utf-8") == source.read_text(encoding="utf-8")
        row = next(x for x in (root / "knowledge/CLEANROOM-REVIEW.md").read_text(encoding="utf-8").splitlines() if f"/{name}.gml |" in x)
        assert "| pending |" in row             # a review is signed by a person, never by this script
    assert install.install(root) == []
    install.install(root, remove=True)
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before
