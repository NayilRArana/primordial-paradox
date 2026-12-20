"""Whole fight harness: mulberry32 determinism, bot limits, run CLI and (when built) a smoke fight."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from helpers import ENGINE
from fights import prepare
from fights import run as fights_run

needs_node = pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed")
HARNESS = ENGINE / "fights" / "harness.js"
BOTS = ENGINE / "fights" / "bots.js"
GAME_JS = ENGINE / "out" / "fights" / "game.js"


def node_eval(code):
    done = subprocess.run(["node", "-e", code], capture_output=True, text=True, cwd=str(ENGINE))
    assert done.returncode == 0, done.stderr
    return done.stdout


@needs_node
def test_mulberry32_is_deterministic_and_seed_sensitive():
    code = (
        "const fs=require('fs'),vm=require('vm');"
        "vm.runInThisContext(fs.readFileSync(" + json.dumps(str(BOTS)) + ",'utf-8'));"
        "const m=globalThis.__fights_bots.mulberry32;"
        "const a=m(42),b=m(42),c=m(43);"
        "console.log(JSON.stringify([[a(),a(),a()],[b(),b(),b()],[c(),c(),c()]]));"
    )
    first, second, other = json.loads(node_eval(code))
    assert first == second
    assert first != other
    assert all(0.0 <= x < 1.0 for x in first)


@needs_node
def test_bot_skill_limits_match_the_spec():
    code = (
        "const fs=require('fs'),vm=require('vm');"
        "vm.runInThisContext(fs.readFileSync(" + json.dumps(str(BOTS)) + ",'utf-8'));"
        "console.log(JSON.stringify(globalThis.__fights_bots.SKILLS));"
    )
    skills = json.loads(node_eval(code))
    assert skills == {
        "beginner": {"delay": 21, "replan": 18, "near": 3, "worse": 0.25, "horizon": 14},
        "average": {"delay": 15, "replan": 12, "near": 4, "worse": 0.1, "horizon": 26},
        "expert": {"delay": 12, "replan": 9, "near": 6, "worse": 0.03, "horizon": 42},
    }


def harness_jobs(jobs, synthetic=True):
    cmd = ["node", str(HARNESS)] + (["--synthetic"] if synthetic else [])
    text = "\n".join(json.dumps(j) for j in jobs) + "\n"
    done = subprocess.run(cmd, input=text, capture_output=True, text=True, cwd=str(ENGINE), timeout=300)
    assert done.returncode == 0, done.stderr
    return [json.loads(line) for line in done.stdout.splitlines() if line.strip()]


@needs_node
def test_harness_synthetic_fight_is_deterministic():
    """The same seed twice gives the same fight; a different seed runs its own course."""
    job = {"encounter": "percy", "seed": 42, "skill": "average", "policy": "kill", "power": None}
    jobs = [job, dict(job), dict(job, seed=43, skill="expert")]
    results = harness_jobs(jobs)
    assert len(results) == 3, results
    assert results[0] == results[1]
    assert results[0]["result"] in ("won", "spared", "defeat", "interrupted", "stuck", "crashed")
    assert results[0]["result"] != "crashed", results[0]
    assert results[0]["ticks"] > 0


@needs_node
def test_harness_synthetic_spare_policy_talks_then_spares():
    job = {"encounter": "percy", "seed": 7, "skill": "expert", "policy": "spare"}
    (result,) = harness_jobs([job])
    assert result["result"] == "spared", result


def test_run_argument_parsing():
    args = fights_run.build_parser().parse_args(
        ["--encounter", "percy", "--skill", "average", "--policy", "kill", "--count", "1000",
         "--pattern", "m2_percy_edges", "--pattern", "m2_percy_above,m2_percy_boards",
         "--power", "tide", "--first", "500", "--workers", "4", "--json"])
    assert args.encounter == "percy" and args.count == 1000 and args.first == 500
    assert fights_run.patterns_of(args) == ["m2_percy_edges", "m2_percy_above", "m2_percy_boards"]
    jobs = fights_run.jobs_for(args)
    assert jobs[0]["seed"] == 500 and jobs[-1]["seed"] == 1499 and len(jobs) == 1000
    assert jobs[0]["patterns"] == ["m2_percy_edges", "m2_percy_above", "m2_percy_boards"]
    summary = fights_run.summarize(args, [
        {"seed": 500, "result": "won", "ticks": 100, "turns": 3, "hits": {"a": 1}},
        {"seed": 501, "result": "defeat", "ticks": 50, "turns": 1, "hits": {"a": 2, "b": 1}},
    ])
    assert summary["results"]["won"] == 1 and summary["results"]["defeat"] == 1
    assert summary["hits"] == {"a": 3, "b": 1}


def test_prepare_stamp_detects_changes(tmp_path):
    root = tmp_path / "src"
    root.mkdir()
    one = root / "a.gml"
    one.write_text("one", encoding="utf-8")
    inputs = prepare.collect_inputs([root])
    game_js = tmp_path / "game.js"
    game_js.write_text("// built", encoding="utf-8")
    stamp = tmp_path / "stamp.json"
    stamp.write_text(json.dumps({"inputs": inputs}), encoding="utf-8")
    assert not prepare.needs_build(game_js, stamp, prepare.collect_inputs([root]))
    one.write_text("changed, longer", encoding="utf-8")
    assert prepare.needs_build(game_js, stamp, prepare.collect_inputs([root]))
    (root / "b.gml").write_text("new", encoding="utf-8")
    assert prepare.needs_build(game_js, stamp, prepare.collect_inputs([root]))
    assert prepare.needs_build(tmp_path / "missing.js", stamp, prepare.collect_inputs([root]))


@pytest.mark.skipif(not GAME_JS.exists(), reason="out/fights/game.js not built; run python -m fights.prepare")
def test_end_to_end_smoke_fight_count_3():
    """Three real fights through fights.run, only when the bundle is already built."""
    done = subprocess.run(
        [sys.executable, "-m", "fights.run", "--encounter", "percy", "--skill", "average",
         "--policy", "kill", "--count", "3", "--json"],
        capture_output=True, text=True, cwd=str(ENGINE), timeout=1200)
    assert done.returncode == 0, done.stdout + done.stderr
    summary = json.loads(done.stdout.strip().splitlines()[-1])
    assert summary["count"] == 3
    assert sum(summary["results"].values()) == 3
    assert all(f["result"] in ("won", "spared", "defeat", "interrupted", "stuck", "crashed")
               for f in summary["fights"])
