#!/usr/bin/env python3
"""play_r5_maps.py: round 5 in-game map pass (brief-r5-maps).

One new-game warp phase per map in data/maps/all.json, using the proven
phaseB/phaseH pattern from tools/play_r2_all.py: PP_WARP "<map>:<spawn>",
title legs, overwrite answer, autosave wait, screenshot on arrival, walk a
short leg in two directions, screenshot again. Saves are restored from
D:/Temp/pp-tmp/r3-saves-backup before every phase and in a finally block,
and sha256 of the slots is printed before and after. Frames go to
knowledge/round2-2026-12-02/r5-frames/. Anything a warp cannot reach is
reported NOT PLAYED with the log line, never faked.
"""
import hashlib
import os
import shutil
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
import play_r2_all as r2  # noqa: E402

cap.KEY_CODES.setdefault("tab", 0x09)
cap.KEY_CODES.setdefault("escape", 0x1B)

R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
FRAMES = os.path.join(R2, "r5-frames")
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/r3-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_r5_maps_game.log")

MAPS = [
    ("ship_small", "ship_small"),
    ("ship_cabin", "ship_cabin:from_deck"),
    ("quay", "southampton_town_quay:start"),
    ("quay_dock_office", "quay_dock_office:from_quay"),
    ("drive_west", "drive_m4_corridor:start"),
    ("drive_east", "drive_m4_corridor:arrive"),
    ("montefiore", "wessex_lane_montefiore:start"),
    ("high_street", "southampton_high_street:start"),
    ("court", "wessex_lane_montefiore_court:start"),
    ("halls_car_park", "halls_car_park:start"),
]


def restore_saves():
    for n in (1, 2, 3):
        src = os.path.join(BACKUP, "pp_save_0%d.json" % n)
        dst = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        if os.path.isfile(src):
            shutil.copyfile(src, dst)
    print("P: saves restored from backup", flush=True)


def sha256_slots():
    out = {}
    for n in (1, 2, 3):
        p = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        try:
            out[n] = hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
        except OSError:
            out[n] = "missing"
    return out


class Session:
    def __init__(self, label, extra):
        self.n = 0
        self.label = label
        # wait_s 600: the gate waits for 120 s of quiet instead of refusing
        # the moment after this driver's own key presses reset the idle clock.
        policy = pp_launch.Policy(show=False, sound=False, wait_s=600.0, force=False)
        if not policy.gate(label):
            raise SystemExit("idle gate refused launch for " + label)
        exe, win = ctf.build()
        if os.path.exists(LOG_PATH):
            os.remove(LOG_PATH)
        self.run = pp_launch.start_game(exe, win, log_path=LOG_PATH, policy=policy,
                                        label=label, extra=extra)
        match = cap.find_window(lambda h, pid, t, v, r: v and pid == self.run.process.pid
                                and cap.GAME_WINDOW_TITLE.lower() in t.lower(), timeout_s=25)
        if match is None:
            raise SystemExit("no game window for " + label)
        self.hwnd = match[0]
        policy.place(self.hwnd, cap.get_window_rect(self.hwnd))
        time.sleep(3)
        cap.ensure_key_focus(self.hwnd)
        self.tail = ctf.LogTail(LOG_PATH)
        os.makedirs(FRAMES, exist_ok=True)

    def shot(self, name):
        self.n += 1
        path = os.path.join(FRAMES, "%s_%03d_%s.png" % (self.label, self.n, name))
        rect = cap.get_window_rect(self.hwnd)
        ok, note = cap.capture_with_pil(rect, path)
        print("P: shot %s %s" % (path, "ok" if ok else note), flush=True)
        return path

    def press(self, key, settle=0.6):
        ctf.press_key(self.hwnd, key)
        time.sleep(settle)

    def hold(self, direction, seconds):
        chw.hold_key(cap, self.hwnd, cap.KEY_CODES[direction], seconds)
        time.sleep(0.4)

    def wait_log(self, needle, timeout_s):
        line, _ = self.tail.wait(lambda l: needle in l, timeout_s)
        print("P: log %r -> %s" % (needle, line), flush=True)
        return line

    def finish(self):
        self.tail.pump()
        time.sleep(1)
        try:
            cap.close_window(self.hwnd)
        except Exception:
            pass
        time.sleep(2)
        self.run.finish()
        text = ""
        try:
            text = open(LOG_PATH, "r", encoding="utf-8", errors="replace").read()
        except OSError:
            pass
        hits = {n: text.count(n) for n in
                ["PP: autosave,", "PP warp: wrote", "PP: hud ", "map did not load",
                 "PP: blocked move to", "PP: battle start "]}
        print("P: needle hits " + str(hits), flush=True)
        return hits


def run_map(label, warp):
    restore_saves()
    try:
        s = Session(label, {"PP_WARP": warp})
    except SystemExit as exc:
        print("P: %s NOT PLAYED: %s" % (label, exc), flush=True)
        return {"played": False, "reason": str(exc)}
    try:
        for _at_s, key in ctf.TITLE_LEG:
            time.sleep(1.5)
            s.press(key, 0.8)
        s.shot("title_after_legs")
        s.press("left", 0.8)
        s.press("z", 1.0)
        for _ in range(4):
            s.press("z", 1.2)
        s.wait_log("PP: autosave,", 90)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.shot("arrival")
        s.hold("up", 1.0)
        s.shot("walked_up")
        s.hold("down", 1.0)
        s.shot("walked_down")
        hits = s.finish()
        played = hits.get("PP: autosave,", 0) > 0
        return {"played": played, "hits": hits, "warp": warp}
    finally:
        restore_saves()


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    print("P: sha256_slots_before " + str(sha256_slots()), flush=True)
    results = {}
    for label, warp in MAPS:
        if only and label != only:
            continue
        print("P: === phase %s warp %s ===" % (label, warp), flush=True)
        results[label] = run_map(label, warp)
    print("P: sha256_slots_after " + str(sha256_slots()), flush=True)
    print("P: results " + str(results), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
