#!/usr/bin/env python3
"""play_r13_verify.py: guarded in-game verification for ROUND 12 and VERIFY R13.

Phase W (R12 wall): craft slot 2 to southampton_town_quay at (8,9), all
percy flags removed so the (10,9) pedestrian is hidden (it is drawn only
after percy_resolved). Before the fix pp_world_blocked treated that hidden
trigger as solid: the player never crossed x=10. Now the player walks right
through it. Frames: r13-wall-before.png, r13-wall-after.png,
r13-wall-after2.png.

Phase B (Zander sprite + boss intro + sound): craft slot 2 to (23,36),
percy flags removed, trigger quay_percy_encounter, capture the boss intro
frames and the battle screen with Zander in his box (r13-boss-*.png,
r13-battle-zander.png). Runs with sound=True (PP_MUTE cleared) so the game
log proves music and hit cues played.

Saves: backup first, restore in finally, sha256 printed before and after.
Every key is sent through the guarded harness (foreground window checked
before every key by capture_title.ensure_key_focus). One game instance at a
time, window off the primary screen.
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
LOG_PATH = os.path.join(ROOT, "build", "play_r14_verify.log")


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


def craft_save(x, y):
    p = os.path.join(SAVE_DIR, "pp_save_02.json")
    raw = open(p, "rb").read()
    doc = json.loads(raw[4:].decode("utf-8"))
    for f in ("percy_killed", "percy_spared", "percy_recruited", "demo_complete",
              "percy_resolved", "kill_percy"):
        doc["flags"].pop(f, None)
    doc["map"] = "southampton_town_quay"
    doc["x"] = float(x)
    doc["y"] = float(y)
    doc["spawn"] = "start"
    for f in ("morgan_killed", "morgan_resolved", "kill_morgan_gate"):
        doc["flags"][f] = True
    body = json.dumps(doc).encode("utf-8")
    open(p, "wb").write(struct.pack("<I", len(body)) + body)
    print("P: crafted slot 2 at (%s,%s), percy flags cleared" % (x, y), flush=True)


class Session:
    def __init__(self, label, extra):
        self.n = 0
        self.label = label
        policy = pp_launch.Policy(show=False, sound=True, wait_s=600.0, force=False)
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
        path = os.path.join(R2, name)
        ok, note = cap.capture_with_pil(cap.get_window_rect(self.hwnd), path)
        print("P: shot %s %s" % (path, "ok" if ok else note), flush=True)
        return path

    def press(self, key, settle=0.7):
        cap.ensure_key_focus(self.hwnd)
        ctf.press_key(self.hwnd, key)
        time.sleep(settle)

    def hold(self, direction, seconds):
        cap.ensure_key_focus(self.hwnd)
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
        except Exception as err:  # noqa: BLE001
            print("P: window close note %r" % (err,), flush=True)
        time.sleep(2)
        self.run.finish()
        text = ""
        try:
            text = open(LOG_PATH, "r", encoding="utf-8", errors="replace").read()
        except OSError:
            pass
        hits = {n: text.count(n) for n in
                ["PP_LOAD_SLOT continued", "muted", "sound",
                 "kirin", "hit", "music", "PP: music", "battle", "quay_percy_encounter"]}
        print("P: needle hits " + str(hits), flush=True)
        return hits


def phase_wall():
    craft_save(8, 9)
    s = Session("r13w", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.shot("r13-wall-before.png")
        s.hold("right", 1.8)
        s.shot("r13-wall-after.png")
        s.hold("right", 1.2)
        s.shot("r13-wall-after2.png")
        return s.finish()
    finally:
        restore_saves()


def phase_boss():
    craft_save(23, 36)
    s = Session("r14b", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.shot("r14-boss-at-percy.png")
        s.press("z", 1.5)
        s.wait_log("quay_percy_encounter", 30)
        for _ in range(3):
            s.press("z", 1.2)
        s.shot("r14-boss-stance.png")
        for _ in range(3):
            s.press("z", 1.2)
        s.shot("r14-boss-1.png")
        time.sleep(1.5)
        s.shot("r14-boss-2.png")
        for _ in range(4):
            s.press("z", 1.0)
        s.shot("r14-zander.png")
        for _ in range(8):
            s.press("z", 1.1)
        s.shot("r14-battle-zander2.png")
        return s.finish()
    finally:
        restore_saves()


def main():
    print("P: sha256 before " + str(sha256_slots()), flush=True)
    backup_saves()
    try:
        phase_boss()
    finally:
        restore_saves()
    print("P: sha256 after " + str(sha256_slots()), flush=True)
    print("P: done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
