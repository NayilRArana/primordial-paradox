import copy
import json
import os
import subprocess
import sys
from fractions import Fraction

import pytest

from bhe import bots, replay
from bhe.recipe import compile_pattern, load_pattern, read_file
from helpers import CHECK, ENGINE, M1

GOLDEN = sorted((ENGINE / "golden").glob("*.json"))


@pytest.fixture
def aimed():
    return load_pattern(M1, "m1_aimed")


def test_record_then_replay_matches_every_tick(aimed):
    for pid in read_file(M1):
        pat = load_pattern(M1, pid)
        for seed in range(20):
            data = json.loads(json.dumps(replay.record(pat, seed, bots.wander(seed))))
            assert replay.play(data, pat).tick == len(data["hashes"]) == data["result"]["ticks"]


def test_recording_twice_is_identical_and_seeds_matter(aimed):
    a = replay.record(aimed, 3, bots.wander(3))
    assert a == replay.record(aimed, 3, bots.wander(3))
    assert a["hashes"] != replay.record(aimed, 4, bots.wander(3))["hashes"]


def test_one_changed_input_is_found_at_its_tick(aimed):
    data = replay.record(aimed, 1, bots.script("N20 R10 L10"))
    bad = copy.deepcopy(data)
    assert bad["inputs"][1] == [2, 10]
    bad["inputs"][1:2] = [[2, 5], [1, 1], [2, 4]]
    with pytest.raises(replay.ReplayMismatch) as err:
        replay.play(bad, aimed)
    assert err.value.tick == 26


def test_one_changed_hash_is_found_at_its_tick(aimed):
    data = replay.record(aimed, 1, bots.still)
    data["hashes"][199] = "0" * 16
    with pytest.raises(replay.ReplayMismatch) as err:
        replay.play(data, aimed)
    assert err.value.tick == 200


def test_shortened_or_lengthened_replays_fail(aimed):
    data = replay.record(aimed, 1, bots.still)
    short, long = copy.deepcopy(data), copy.deepcopy(data)
    short["inputs"][-1][1] -= 1
    short["hashes"].pop()
    long["inputs"][-1][1] += 1
    long["hashes"].append("0" * 16)
    for bad in (short, long):
        with pytest.raises(replay.ReplayMismatch):
            replay.play(bad, aimed)


def test_edited_pattern_and_damaged_files_are_refused(aimed):
    data = replay.record(aimed, 1, bots.still)
    raw = read_file(M1)["m1_aimed"]
    raw["frames"][0]["speed"] = 2
    with pytest.raises(replay.ReplayError, match="has changed"):
        replay.play(data, compile_pattern(raw))
    for name, value in (("inputs", [[16, 1]]), ("inputs", [[0, 0]]), ("inputs", [[0, 1, -5]]), ("seed", 1.5), ("format", 1),
                        ("band", 1), ("hashes", [])):
        with pytest.raises(replay.ReplayError):
            replay.play({**data, name: value}, aimed)


def test_bands_and_player_speed_are_recorded():
    raw = read_file(CHECK)["check_motion_at_marker"]
    pat = compile_pattern(raw, 2, Fraction("1.15"))
    data = json.loads(json.dumps(replay.record(pat, 5, bots.slowed(bots.wander(5), 32768))))
    assert (data["band"], data["speed_mult"], data["inputs"][0][2]) == (2, 1.15, 32768)
    again = replay.pattern_of(data, read_file(CHECK))
    assert again.fingerprint == pat.fingerprint
    replay.play(data, again)
    with pytest.raises(replay.ReplayError, match="band 2"):
        replay.play(data, compile_pattern(raw, 1))


def test_script_inputs():
    class At:
        tick = 0
    source, got = bots.script("N2 R1 DL2"), []
    for At.tick in range(6):
        got.append(source(At))
    assert got == [0, 0, 2, 9, 9, 0]
    with pytest.raises(ValueError):
        bots.script("X3")


@pytest.mark.parametrize("path", GOLDEN, ids=lambda p: p.stem)
def test_golden_replays_still_match(path):
    data = replay.load(path)
    replay.play(data, replay.pattern_of(data, read_file(M1)))


def test_golden_set_is_useful():
    results = [replay.load(p)["result"] for p in GOLDEN]
    assert {replay.load(p)["pattern"] for p in GOLDEN} == set(read_file(M1))
    assert any(r["hits"] for r in results) and any(r["cleared"] for r in results)


def test_separate_processes_agree(tmp_path):
    """Recorded in one interpreter, replayed in another, with different string hashing."""
    out = tmp_path / "r.json"

    def bhe(salt, *args):
        return subprocess.run([sys.executable, "-B", "-m", "bhe", *args], cwd=ENGINE, capture_output=True, text=True,
                              env={**os.environ, "PYTHONHASHSEED": salt})
    assert bhe("1", "record", "m1_aimed", "--seed", "9", "--inputs", "wander", "-o", str(out)).returncode == 0
    done = bhe("2", "replay", str(out))
    assert done.returncode == 0 and done.stdout.startswith("match: all")
    data = json.loads(out.read_text())
    data["hashes"][50] = "0" * 16
    out.write_text(json.dumps(data))
    bad = bhe("3", "replay", str(out))
    assert bad.returncode == 1 and "first difference at tick 51" in bad.stderr
