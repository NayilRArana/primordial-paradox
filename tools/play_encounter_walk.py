#!/usr/bin/env python3
"""play_encounter_walk.py: walk onto each side fight marker in the real build and screenshot the battle (lane ENCOUNTERS).

For each of the six side fights: launch with PP_WARP=<map>:<spawn> and PP_WARP_SHOTS=<tile before the marker> (the game's own
capture door stands the walker there), then hold the arrow key for one tile with real key events and wait for the game's
own "PP: battle start <id>" log line. Screenshots go to output\encounter_walk\<id>_NN_<stage>.png.

    python tools\play_encounter_walk.py [--only quay_gull] [--show]

Idle gate: a scripted run takes the keyboard; do not pass --force without the coordinator's say so.
"""
import argparse
import os
import sys
import time

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import capture_title as cap  # noqa: E402
import pp_launch  # noqa: E402
import capture_talk_fight as ctf  # noqa: E402
import capture_hold_walk as chw  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(ROOT, "output", "encounter_walk")
# id: (map, spawn, tile before the marker, key to hold, hold seconds)
CASES = {
    "quay_gull": ("southampton_town_quay", "start", (24, 8), "down", 0.22),
    "quay_rats": ("southampton_town_quay", "start", (23, 17), "down", 0.22),
    "quay_knot": ("southampton_town_quay", "start", (24, 20), "down", 0.22),
    "quay_officer": ("southampton_town_quay", "start", (25, 29), "down", 0.22),
    "quay_wave": ("southampton_town_quay", "start", (27, 30), "down", 0.22),
    "office_slime": ("quay_dock_office", "from_quay", (7, 9), "down", 0.22),
}


def shot(hwnd, tag, n, stage):
    path = os.path.join(OUT, "%s_%02d_%s.png" % (tag, n, stage))
    ok, note = cap.capture_with_pil(cap.get_window_rect(hwnd), path)
    if not ok:
        print("E: shot failed %s" % note)
        return None
    box, _score, _why = cap.viewport_box_and_score(path)
    if box is not None:
        im = Image.open(path)
        l, t, a, b = box
        if a > 700 and b > 700 and (a < l or b < t or (a - l) != 768):
            a, b = l + a, t + b
        im.crop((l, t, a, b)).save(path)
    print("E: shot %s" % path)
    return path


def run_case(eid, policy):
    mp, spawn, tile, key, hold = CASES[eid]
    exe_path, win_path = ctf.build()
    log = os.path.join(ROOT, "build", "encounter_walk_%s.log" % eid)
    if os.path.exists(log):
        os.remove(log)
    run = pp_launch.start_game(exe_path, win_path, log_path=log, policy=policy, label="encounter walk " + eid,
                               extra={"PP_WARP": "%s:%s" % (mp, spawn), "PP_WARP_SHOTS": "%d,%d" % tile})
    cap.start_watchdog(run.process, 240.0)
    result = "no battle"
    hwnd = None
    try:
        match = cap.find_window(lambda h, pid, title, vis, rect: vis and pid == run.process.pid
                                and cap.GAME_WINDOW_TITLE.lower() in title.lower(), timeout_s=25.0)
        if match is None:
            return "no window"
        hwnd = match[0]
        policy.place(hwnd, cap.get_window_rect(hwnd))
        time.sleep(2.5)
        cap.ensure_key_focus(hwnd)
        tail = ctf.LogTail(log)
        started = time.monotonic()
        for at_s, k in ctf.TITLE_LEG:
            now = time.monotonic() - started
            if now < at_s:
                time.sleep(at_s - now)
            ctf.press_key(hwnd, k)
        line, _ = tail.wait(lambda l: l.startswith("PP warp: wrote pp_warp_0"), 60.0)
        if not line:
            return "never reached the map"
        time.sleep(1.0)
        shot(hwnd, eid, 1, "before_step")
        chw.hold_key(cap, hwnd, cap.KEY_CODES[key], hold)
        line, _ = tail.wait(lambda l: l.startswith("PP: battle start"), 8.0)
        if line:
            result = line
            time.sleep(1.2)
            shot(hwnd, eid, 2, "battle_intro")
            time.sleep(2.5)
            shot(hwnd, eid, 3, "battle_after")
        else:
            time.sleep(0.5)
            shot(hwnd, eid, 2, "no_battle")
    finally:
        try:
            if hwnd is not None:
                cap.close_window(hwnd)
        except Exception:  # best effort close
            pass
        time.sleep(2.0)
        run.finish()
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    pp_launch.add_launch_flags(ap)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    policy = pp_launch.policy_from_args(args)
    if not policy.gate("encounter walk"):
        return pp_launch.EXIT_REFUSED
    bad = 0
    for eid in CASES:
        if args.only and eid != args.only:
            continue
        res = run_case(eid, policy)
        ok = eid in res
        bad += (not ok)
        print("RESULT %s: %s %s" % (eid, "OK" if ok else "FAIL", res))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
