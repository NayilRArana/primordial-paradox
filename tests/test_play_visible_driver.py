"""tests/test_play_visible_driver.py: the r9 driver fixes, without a window.

Brief-r9-driver finding 3: later sessions of tools/play_visible.py were
skipped (exit 4) because the driver's own synthetic keys reset the idle
clock, so the full gate could never pass again after session 1. The fix
asks whether REAL input happened since the driver's own last key. The
pure decision function is extracted from the driver source with ast, so
this file imports nothing windowed and runs on any host.

Task 2: visible runs must run with sound. The driver passes sound=True
every session and never sets PP_MUTE=1; pp_launch clears it for sound
runs and must not demand the muted line from a sound run.
"""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


def load_real_input():
    src = open(os.path.join(ROOT, "tools", "play_visible.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "real_input_detected":
            module = ast.Module(body=[node], type_ignores=[])
            namespace = {"REAL_INPUT_TOLERANCE_S": 3.0}
            exec(compile(module, "play_visible.py", "exec"), namespace)
            return namespace["real_input_detected"]
    raise AssertionError("real_input_detected not found in play_visible.py")


def test_no_driver_keys_yet_is_not_real_input():
    fn = load_real_input()
    detected, _note = fn(2.0, 0.0, 1000.0)
    assert detected is False


def test_only_synthetic_input_matches_own_last_key():
    fn = load_real_input()
    # Driver last key 60 s ago, last input of any kind also about 60 s ago.
    detected, _note = fn(61.0, 940.0, 1000.0)
    assert detected is False
    detected, _note = fn(59.0, 940.0, 1000.0)
    assert detected is False


def test_recent_input_after_own_key_is_real_input():
    fn = load_real_input()
    # Someone typed 4 s ago, the driver's own last key was 90 s ago.
    detected, note = fn(4.0, 910.0, 1000.0)
    assert detected is True
    assert "not the driver's" in note


def test_unreadable_idle_with_driver_keys_refuses():
    fn = load_real_input()
    detected, _note = fn(None, 940.0, 1000.0)
    assert detected is True


def test_driver_runs_visible_with_sound_and_never_mutes():
    src = open(os.path.join(ROOT, "tools", "play_visible.py"), encoding="utf-8").read()
    assert "sound=True" in src
    assert "PP_MUTE=1" not in src
    # Later sessions take the synthetic gate, not the full idle gate.
    assert "synthetic gate" in src
    assert "real_input_detected" in src
    # The focus check before every key is still there.
    assert "require_focus()" in src
    # Sound needles include the kirin pair and the hit cues.
    for needle in ("kirin_gather played", "kirin_strike played",
                   "hit_light played", "hit_heavy played"):
        assert needle in src, needle


def test_pp_launch_sound_clears_mute_and_needs_no_muted_line():
    import pp_launch
    env = pp_launch.game_env(sound=True, base={"PP_MUTE": "1", "PATH": "/bin"})
    assert "PP_MUTE" not in env
    # Headless default stays muted.
    assert pp_launch.game_env(base={"PATH": "/bin"})["PP_MUTE"] == "1"
    src = open(os.path.join(ROOT, "tools", "pp_launch.py"), encoding="utf-8").read()
    assert "policy.sound" in src
    assert "no PP: muted line" in src
