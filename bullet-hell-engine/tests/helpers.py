"""Shared by the tests: recipe builders and the path to the parent game checkout."""

from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
GAME = ENGINE.parent
GAME_PATTERNS = GAME / "data" / "patterns" / "all.json"
M1 = ENGINE / "patterns" / "m1.json"
CHECK = ENGINE / "patterns" / "check.json"


def frame(**over):
    out = {"at": 0, "count": 1, "spread": 0, "origin": {"x": 60, "y": 80}, "speed": 1, "angle": 0, "accel": 0,
           "curve": 0, "life": 900, "size": 8, "delay": 0, "jitter_angle": 0, "wobble": {"amp": 0, "period": 60}}
    out.update(over)
    return out


def pattern(*frames, **over):
    out = {"id": "t", "name": "T", "shape": "fan", "length": 100, "aim": "fixed", "max_concurrent": 4,
           "frames": list(frames)}
    out.update(over)
    return out
