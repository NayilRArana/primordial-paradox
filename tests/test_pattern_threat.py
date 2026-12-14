"""Phase M item 1 (2026-12-13): every pattern in data/patterns/all.json actually reaches the player's box area and threatens a hit
on the default player path (the marker standing at the arena centre): some hazard comes within THREAT_PX of it, and some hazard enters
the arena. The safe path test (test_new_patterns) still has to hold, so a pattern both threatens and can be survived."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import pattern_threat as pt  # noqa: E402
import test_new_patterns as tnp  # noqa: E402

PATS = json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]


def test_every_pattern_threatens_the_player_box():
    bad = [(p["id"], pt.threat_gap(p)) for p in PATS if pt.threat_gap(p) > pt.THREAT_PX]
    assert not bad, bad


def test_every_pattern_has_hazards_that_enter_the_arena():
    bad = [p["id"] for p in PATS if pt.enters_arena(p)[0] == 0]
    assert not bad, bad


def test_a_standing_player_is_actually_hit_by_the_sting_patterns_and_a_safe_path_still_exists():
    assert pt.threat_gap(next(p for p in PATS if p["id"] == "sig_gull")) <= pt.THREAT_PX
    for p in PATS:
        if p["id"].startswith(("sig_", "army_")):
            assert tnp.safe_path_exists(p), p["id"]


def test_the_checker_itself_catches_a_pattern_that_misses():
    miss = {"id": "x", "shape": "fan", "length": 120, "aim": "fixed", "max_concurrent": 4, "fx": [],
            "frames": [{"at": 10, "count": 1, "spread": 0, "origin": {"x": 60, "y": 62}, "speed": 1.0, "angle": 180, "accel": 0.0, "curve": 0,
                        "life": 60, "size": 8, "delay": 0, "jitter_angle": 0, "wobble": {"amp": 0, "period": 60}}]}
    assert pt.threat_gap(miss) > pt.THREAT_PX
