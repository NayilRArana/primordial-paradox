"""Shared by the tests: recipe builders and the path to the parent game checkout."""

from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
GAME = ENGINE.parent
GAME_PATTERNS = GAME / "data" / "patterns" / "all.json"
M1 = ENGINE / "patterns" / "m1.json"
M2 = ENGINE / "patterns" / "m2.json"
CHECK = ENGINE / "patterns" / "check.json"


def engine_only(raw):
    """True when a recipe uses engine-only fields the shipped game GML does not implement."""
    if {"actor", "mode", "shifts"} & set(raw):
        return True
    return any({"warn", "moves", "fade", "unseen", "echo"} & set(f) for f in raw.get("frames", []))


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


def step(after, **over):
    """One moves step: after ticks since the last step, or \"edge\", plus any of aim, turn, speed, accel, curve, burst."""
    out = {"after": after}
    out.update(over)
    return out


def burst(**over):
    """One burst, with the fields every burst needs already filled."""
    out = {"count": 3, "spread": 60, "speed": 1, "life": 100, "size": 8}
    out.update(over)
    return out


def moves_frame(**over):
    """A frame that stands still with a warning, then aims, then dives: the shape of a hanging trident."""
    out = frame(speed=0, angle=90, warn=20, moves=[step(20, aim=True), step(42, speed=2)])
    out.update(over)
    return out
