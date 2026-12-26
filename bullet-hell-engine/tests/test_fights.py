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


# ---- W4: harness look contract, bot guard/lines/power/faint/unseen/slowed ----

def _haz(cx, cy, sprite="bul", speed=2, dir_deg=180, size=8):
    return {"x": cx - size / 2, "y": cy - size / 2, "size": size, "sprite": sprite,
            "dir": dir_deg, "speed": speed, "age": 0}


def _look(tick, hazards, mode=0, facing=None, lines=None, line=None, power=None,
          glide=0, shift_in=0, feet=None, marker=(124, 116)):
    return {"tick": tick, "phase": 5, "phase_steps": tick,
            "arena": {"marker": {"x": marker[0], "y": marker[1]},
                      "geometry": {"x1": 48, "y1": 70, "x2": 208, "y2": 170},
                      "mode": mode, "facing": facing, "line": line, "lines": lines,
                      "glide": glide, "shift_in": shift_in,
                      "unseen_feet": feet, "pp_bhe_unseen_feet": feet,
                      "warn_steps": 0, "power": power, "hazards": hazards}}


def bot_outputs(looks, skill="expert", power="", seed=1, steady=True):
    # Looks go in on stdin, not in the -e string: a long fight would pass the Windows command line limit.
    # steady replaces the bot random stream with one that never takes the worse choice and never parries,
    # so a planning assertion is not at the mercy of the 0.03 worse chance. The stream is the harness's to give.
    rng_js = "(()=>0.99)" if steady else "B.mulberry32(" + str(seed) + ")"
    code = (
        "const fs=require('fs'),vm=require('vm');"
        "vm.runInThisContext(fs.readFileSync(" + json.dumps(str(BOTS)) + ",'utf-8'));"
        "const B=globalThis.__fights_bots;"
        "const bot=B.makeBot({skill:" + json.dumps(skill) + ",policy:'kill',rng:" + rng_js + ",power:" + json.dumps(power) + "});"
        "const looks=JSON.parse(fs.readFileSync(0,'utf-8'));"
        "console.log(JSON.stringify(looks.map((l)=>bot.step(l))));"
    )
    done = subprocess.run(["node", "-e", code], input=json.dumps(looks), capture_output=True, text=True,
                          cwd=str(ENGINE), timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


DIR_KEYS = (37, 38, 39, 40)


def _any_key(outputs, keys, lo=0, hi=None):
    window = outputs[lo:hi]
    return any(k in tick_keys for tick_keys in window for k in keys)


@needs_node
def test_bot_guard_turns_the_shield_after_the_delay_not_before():
    """Expert delay is 12: a shot appearing at tick 31 is not answered until a plan uses a sighting that has it."""
    looks = []
    for tick in range(1, 91):
        hazards = [] if tick <= 30 else [_haz(196 - 2 * (tick - 31), 120)]
        looks.append(_look(tick, hazards, mode=1, facing=0))
    out = bot_outputs(looks, power="")
    assert not _any_key(out, (39,), hi=43), out[:43]
    assert _any_key(out, (39,), lo=45)
    assert not _any_key(out, (90,))


@needs_node
def test_bot_guard_keeps_a_facing_that_already_blocks():
    """Facing right against a shot from the right: staying put is the plan, no turn key is spent."""
    looks = [_look(tick, [_haz(196 - 2 * (tick - 1), 120)], mode=1, facing=1) for tick in range(1, 61)]
    out = bot_outputs(looks, power="")
    assert not _any_key(out, (39,)), out


@needs_node
def test_bot_lines_hops_off_a_line_with_shots_converging_on_it():
    looks = []
    for tick in range(1, 81):
        step = tick - 1
        hazards = [_haz(68 + 2 * step, 120), _haz(188 - 2 * step, 120)]
        looks.append(_look(tick, hazards, mode=2, lines=[95, 120, 145], line=1))
    out = bot_outputs(looks, power="")
    assert _any_key(out, (38, 40)), out


@needs_node
def test_bot_spends_a_ready_power_in_guard_and_lines_not_when_discharged():
    full_flash = {"kind": "flash", "charge": 180, "full": True, "active": False}
    flat_flash = {"kind": "flash", "charge": 0, "full": False, "active": False}
    # Guard: shots from the right and from above arrive together, so no one facing blocks both.
    guard_looks = []
    for tick in range(1, 71):
        step = tick - 1
        hazards = [_haz(180 - 2 * step, 120), _haz(128, 68 + 2 * step, dir_deg=270)]
        guard_looks.append(_look(tick, hazards, mode=1, facing=0, power=full_flash))
    out = bot_outputs(guard_looks, power="flash")
    assert _any_key(out, (90,)), out
    guard_flat = [dict(l, arena=dict(l["arena"], power=flat_flash)) for l in guard_looks]
    out = bot_outputs(guard_flat, power="flash")
    assert not _any_key(out, (90,)), out
    # Lines: shots converge on every line, so no single hop or run along a line is clean.
    full_tide = {"kind": "tide", "charge": 180, "full": True, "active": False}
    flat_tide = {"kind": "tide", "charge": 0, "full": False, "active": False}
    line_looks = []
    for tick in range(1, 71):
        step = tick - 1
        hazards = []
        for cy in (95, 120, 145):
            hazards.append(_haz(68 + 2 * step, cy, size=16, dir_deg=0))
            hazards.append(_haz(188 - 2 * step, cy, size=16))
        line_looks.append(_look(tick, hazards, mode=2, lines=[95, 120, 145], line=1, power=full_tide))
    out = bot_outputs(line_looks, power="tide")
    assert _any_key(out, (90,)), out
    line_flat = [dict(l, arena=dict(l["arena"], power=flat_tide)) for l in line_looks]
    out = bot_outputs(line_flat, power="tide")
    assert not _any_key(out, (90,)), out


@needs_node
def test_bot_ignores_a_faint_only_shot_and_dodges_a_solid_one():
    for sprite, seen in (("bul_faint", False), ("bul", True)):
        looks = [_look(tick, [_haz(128, 70 + 2 * (tick - 1), sprite=sprite, dir_deg=270)]) for tick in range(1, 61)]
        out = bot_outputs(looks, power="")
        if seen:
            assert _any_key(out, DIR_KEYS), (sprite, out)
        else:
            assert not _any_key(out, DIR_KEYS), (sprite, out)


@needs_node
def test_bot_carries_an_unseen_hazard_and_reads_the_feet_glint():
    # A shot toward the player, drawn for ticks 1 to 30, then unseen. The track is carried in a straight line.
    looks = []
    for tick in range(1, 71):
        hazards = [_haz(128, 70 + (tick - 1), dir_deg=270, speed=1)] if tick <= 30 else []
        looks.append(_look(tick, hazards))
    out = bot_outputs(looks, power="")
    assert _any_key(out, DIR_KEYS, lo=42, hi=63), out[42:63]
    # The feet glint is the enemy body in free play: stepping away from it is the plan.
    looks = [_look(tick, [], feet={"x": 128, "y": 140}) for tick in range(1, 41)]
    out = bot_outputs(looks, power="")
    assert _any_key(out, DIR_KEYS), out
    # In guard the feet are not read as a shot: facing up with nothing coming keeps the shield still.
    looks = [_look(tick, [], mode=1, facing=0, feet={"x": 128, "y": 140}) for tick in range(1, 41)]
    out = bot_outputs(looks, power="")
    assert not _any_key(out, DIR_KEYS), out


@needs_node
def test_bot_reads_slowed_time_at_half_nominal_speed():
    """Same gap, same nominal speed 4. Moving at 1 a tick under slow active is not dodged in the first window."""
    slow_power = {"kind": "slow", "charge": 180, "full": True, "active": 60, "active_ticks": 60}
    runners = {}
    for name, step_px, power in (("slow", 1, slow_power), (("full", 4, None))):
        looks = []
        for tick in range(1, 61):
            hazards = [] if tick <= 20 else [_haz(290 - step_px * (tick - 21), 120, speed=4)]
            looks.append(_look(tick, hazards, power=power))
        runners[name] = bot_outputs(looks, power="")
    assert _any_key(runners["full"], DIR_KEYS, lo=20, hi=46), runners["full"][20:46]
    assert not _any_key(runners["slow"], DIR_KEYS, lo=20, hi=46), runners["slow"][20:46]


@needs_node
def test_bot_does_not_spend_a_power_while_gliding_and_stops_planning_at_a_shift():
    flash = {"kind": "flash", "charge": 180, "full": True, "active": False}
    # Guard against shots from the right and above arriving together: no facing is clean, so a plain
    # sighting spends the power, and a gliding sighting (nothing can hit on the way) spends nothing.
    def guard_looks(glide):
        out = []
        for tick in range(1, 41):
            step = tick - 1
            hazards = [_haz(180 - 2 * step, 120), _haz(128, 68 + 2 * step, dir_deg=270)]
            out.append(_look(tick, hazards, mode=1, facing=0, glide=glide, power=flash))
        return out
    out = bot_outputs(guard_looks(60), power="flash")
    assert not _any_key(out, (90,)), out
    out = bot_outputs(guard_looks(0), power="flash")
    assert _any_key(out, (90,)), out
    # A shift 17 ticks away in every sighting caps planning 5 ticks ahead of the delayed view, where these
    # shots have not arrived yet, so no power is spent for them. Once the shift is released the same shots
    # are in reach of the plan and the power is spent.
    shift_looks = []
    for tick in range(1, 81):
        shift_in = 17 if tick <= 40 else 0
        step = tick - 1
        hazards = [_haz(210 - step, 120, speed=1), _haz(128, 38 + step, dir_deg=270, speed=1)]
        shift_looks.append(_look(tick, hazards, mode=1, facing=0, shift_in=shift_in, power=flash))
    out = bot_outputs(shift_looks, power="flash")
    assert not _any_key(out, (90,), hi=54), out[:54]
    assert _any_key(out, (90,), lo=54), out[54:]


@needs_node
def test_harness_look_publishes_the_wire_contract(tmp_path):
    """look() normalizes mode, glide, shift, power and unseen feet, and defaults sanely when the wire has none."""
    probe = tmp_path / "probe.js"
    probe.write_text(
        "const fs=require('fs'),vm=require('vm');\n"
        "const src=fs.readFileSync(process.argv[2],'utf-8');\n"
        "const BT=String.fromCharCode(96);\n"
        "function grab(a,b){const i=src.indexOf(a);const j=src.indexOf(b,i);return src.slice(i+a.length,j);}\n"
        "const synth=grab('const SYNTHETIC = '+BT,BT+';\\n\\n// ---- main');\n"
        "const bridge=grab('const BRIDGE = '+BT,BT+';\\n\\n// ---- a minimal synthetic');\n"
        "const tail='globalThis.__probe_one=(()=>{'\n"
        " +' $global.pp.battle={arena:{pattern:{id:\"x\"},hits:1,warn_steps:0,phase_steps:0,ended:false,capped:false,'\n"
        " +'marker:{x:10,y:20,inv:0},geometry:{x1:0,y1:0,x2:100,y2:100},mode:2,facing:1,line:1,lines:[95,120,145],'\n"
        " +'glide:7,shift_in:33,pp_bhe_unseen_feet:[44,55],pp_bhe_power_kind:4,pp_bhe_power_charge:90,'\n"
        " +'pp_bhe_power_active:61,pp_bhe_power_aim_x:12,pp_bhe_power_aim_y:34,'\n"
        " +'hazards:[{x:1,y:2,size:8,sprite:\"bul_faint\",dir:90,speed:2,age:3,alive:true}]}};'\n"
        " +' return globalThis.__fights_bridge.look(9);})();\\n'\n"
        " +'globalThis.__probe_two=(()=>{'\n"
        " +' $global.pp.battle={arena:{marker:{x:1,y:2,inv:0},geometry:{x1:0,y1:0,x2:10,y2:10},hazards:[]}};'\n"
        " +' return globalThis.__fights_bridge.look(3);})();\\n';\n"
        "vm.runInThisContext(synth+'\\n'+bridge+'\\n'+tail);\n"
        "console.log(JSON.stringify({one:globalThis.__probe_one,two:globalThis.__probe_two}));\n",
        encoding="utf-8")
    done = subprocess.run(["node", str(probe), str(HARNESS)], capture_output=True, text=True, cwd=str(ENGINE), timeout=120)
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    arena = got["one"]["arena"]
    assert arena["mode"] == 2 and arena["facing"] == 1 and arena["lines"] == [95, 120, 145]
    assert arena["glide"] == 7 and arena["shift_in"] == 33 and arena["line"] == 1
    assert arena["unseen_feet"] == {"x": 44, "y": 55} and arena["pp_bhe_unseen_feet"] == {"x": 44, "y": 55}
    assert arena["power"]["kind"] == "slow" and arena["power"]["charge"] == 90
    assert arena["power"]["active"] is True and arena["power"]["active_ticks"] == 61
    assert arena["power"]["aim_x"] == 12 and arena["power"]["aim_y"] == 34
    assert arena["power"]["aim"] == {"x": 12, "y": 34}
    assert arena["hazards"][0]["faint"] is True
    bare = got["two"]["arena"]
    assert bare["mode"] is None and bare["glide"] == 0 and bare["shift_in"] == 0
    assert bare["unseen_feet"] is None and bare["power"] is None


def test_prepare_rebuilds_when_enemies_change():
    roots = [p.resolve() for p in prepare.input_roots()]
    assert (ENGINE / "enemies").resolve() in roots
    assert (ENGINE / "patterns").resolve() in roots
    assert (ENGINE / "web").resolve() in roots


def test_prepare_add_patterns_merges_page_only_files(tmp_path):
    all_json = tmp_path / "all.json"
    all_json.write_text(json.dumps({"patterns": [{"id": "keep_me"}]}), encoding="utf-8")
    prepare._add_patterns(all_json)
    ids = [p["id"] for p in json.loads(all_json.read_text(encoding="utf-8"))["patterns"]]
    assert "keep_me" in ids and "m1_aimed" in ids
    assert "m2_percy_edges" in ids and "m2_ferry_lights" in ids
    count = len(ids)
    prepare._add_patterns(all_json)
    ids2 = [p["id"] for p in json.loads(all_json.read_text(encoding="utf-8"))["patterns"]]
    assert len(ids2) == count and len(set(ids2)) == count

