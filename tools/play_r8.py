#!/usr/bin/env python3
"""play_r8.py: round 8 in-game checks.

Phase A (existing save, pre-fix): load slot 2 (morgan_resolved, hero at 24,27
on the quay), walk south across the bridge to the pier, screenshot. Then
PP_WARP_SHOTS captures the dealer tile (41,18) and the bridge south side.
Phase B (crafted save copy): slot 2 copy with percy flags removed, hero at
23,36 facing Percy at 23,37, confirm to start quay_percy_encounter, capture
the boss intro stance behind its dialogue.
Saves are backed up to D:/Temp/pp-tmp/r8-saves-backup before anything runs
and restored in a finally block, with sha256 printed before and after.
Frames go to knowledge/round2-2026-12-02/ as r8-*.png. Anything not seen
on screen is reported NOT PLAYED.
"""
import hashlib
import json
import os
import shutil
import struct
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

cap.KEY_CODES.setdefault("tab", 0x09)
cap.KEY_CODES.setdefault("escape", 0x1B)

R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/r8-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_r8_game.log")
FRAMES = R2


def sha256_slots():
    out = {}
    for n in (1, 2, 3):
        p = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        try:
            out[n] = hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
        except OSError:
            out[n] = "missing"
    return out


def backup_saves():
    os.makedirs(BACKUP, exist_ok=True)
    for n in (1, 2, 3):
        src = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(BACKUP, "pp_save_0%d.json" % n))
    print("P: saves backed up to " + BACKUP, flush=True)


def restore_saves():
    for n in (1, 2, 3):
        src = os.path.join(BACKUP, "pp_save_0%d.json" % n)
        dst = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        if os.path.isfile(src):
            shutil.copyfile(src, dst)
    print("P: saves restored from backup", flush=True)


def craft_percy_save():
    """Slot 2 copy: morgan_resolved kept, percy flags removed, hero at 23,36."""
    p = os.path.join(SAVE_DIR, "pp_save_02.json")
    raw = open(p, "rb").read()
    doc = json.loads(raw[4:].decode("utf-8"))
    for f in ("percy_killed", "percy_spared", "percy_recruited", "demo_complete",
              "percy_resolved", "kill_percy"):
        doc["flags"].pop(f, None)
    doc["x"] = 23.0
    doc["y"] = 36.0
    doc["spawn"] = "start"
    body = json.dumps(doc).encode("utf-8")
    open(p, "wb").write(struct.pack("<I", len(body)) + body)
    print("P: crafted percy save, flags=" + ",".join(sorted(doc["flags"]))[:200], flush=True)


class Session:
    def __init__(self, label, extra):
        self.n = 0
        self.label = label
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
        except Exception as err:  # noqa: BLE001 - window may already be gone
            print("P: window close note %r" % (err,), flush=True)
        time.sleep(2)
        self.run.finish()
        text = ""
        try:
            text = open(LOG_PATH, "r", encoding="utf-8", errors="replace").read()
        except OSError as err:
            print("P: game log note %r" % (err,), flush=True)
        hits = {n: text.count(n) for n in
                ["PP: autosave,", "PP warp: wrote", "PP: PP_LOAD_SLOT continued",
                 "PP dialogue: scene quay_percy_encounter", "battle phase"]}
        print("P: needle hits " + str(hits), flush=True)
        return hits


def phase_a():
    """Existing save walk south across the bridge, then warp shots."""
    s = Session("r8a", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.shot("a_loaded_quay")
        # Walk south from 24,27 to the bridge and pier: 12 tiles south is
        # about 192 px at 2 px per step, about 1.6 s of hold per 2 tiles.
        s.hold("down", 3.0)
        s.shot("a_bridge_south_1")
        s.hold("down", 3.0)
        s.shot("a_bridge_south_2")
        s.hold("down", 2.0)
        s.shot("a_pier")
        return s.finish()
    finally:
        restore_saves()


def phase_a_shots():
    """Warp shots: dealer tile and bridge south side, from the same save."""
    s = Session("r8a2", {"PP_LOAD_SLOT": "2",
                         "PP_WARP_SHOTS": "41,18;23,33;23,30;23,38"})
    try:
        s.wait_log("PP warp: wrote", 120)
        time.sleep(3)
        s.shot("a2_after_shots")
        return s.finish()
    finally:
        restore_saves()


def phase_b():
    craft_percy_save()
    s = Session("r8b", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.shot("b_at_percy")
        s.press("z", 1.5)
        s.wait_log("PP dialogue: scene quay_percy_encounter", 30)
        # Turn the pre-battle say pages, then the battle starts by itself.
        for _ in range(6):
            s.press("z", 1.2)
        s.shot("b_boss_intro_1")
        time.sleep(1.5)
        s.shot("b_boss_intro_2")
        for _ in range(4):
            s.press("z", 1.2)
        s.shot("b_after_intro")
        return s.finish()
    finally:
        restore_saves()


def main():
    print("P: sha256_slots_before " + str(sha256_slots()), flush=True)
    backup_saves()
    results = {}
    try:
        results["a"] = phase_a()
        results["a2"] = phase_a_shots()
        results["b"] = phase_b()
    finally:
        restore_saves()
    print("P: sha256_slots_after " + str(sha256_slots()), flush=True)
    print("P: results " + str(results), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
