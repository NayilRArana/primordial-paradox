#!/usr/bin/env python3
"""play_r9_battle.py: capture a real in-game Deck Rat battle frame after the HUD fix."""
import os, sys, time, hashlib, shutil
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
import capture_title as cap, pp_launch, capture_talk_fight as ctf
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/r8-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_r9_battle.log")

def restore():
    for n in (1, 2, 3):
        src = os.path.join(BACKUP, "pp_save_0%d.json" % n)
        dst = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        if os.path.isfile(src):
            shutil.copyfile(src, dst)

def main():
    restore()
    print("P: sha before", [hashlib.sha256(open(os.path.join(SAVE_DIR, "pp_save_0%d.json" % n), "rb").read()).hexdigest()[:12] for n in (1, 2, 3)], flush=True)
    try:
        policy = pp_launch.Policy(show=False, sound=False, wait_s=600.0, force=False)
        if not policy.gate("r9battle"):
            print("P: gate blocked", flush=True)
            return 1
        exe, win = ctf.build()
        if os.path.exists(LOG_PATH):
            os.remove(LOG_PATH)
        run = pp_launch.start_game(exe, win, log_path=LOG_PATH, policy=policy, label="r9battle", extra={"PP_LOAD_SLOT": "2"})
        m = cap.find_window(lambda h, pid, t, v, r: v and pid == run.process.pid and cap.GAME_WINDOW_TITLE.lower() in t.lower(), timeout_s=25)
        h = m[0]
        policy.place(h, cap.get_window_rect(h))
        time.sleep(3)
        cap.ensure_key_focus(h)
        tail = ctf.LogTail(LOG_PATH)
        tail.wait(lambda l: "PP_LOAD_SLOT continued" in l, 60)
        time.sleep(3)
        def shot(name):
            path = os.path.join(R2, name)
            cap.capture_with_pil(cap.get_window_rect(h), path)
            print("P: shot", path, flush=True)
        def press(k, s=0.9):
            cap.ensure_key_focus(h)
            ctf.press_key(h, k)
            time.sleep(s)
        # Walk south toward the pier rat encounter, watching the log.
        for i in range(14):
            press("down", 0.7)
            line, _ = tail.wait(lambda l: "battle start" in l, 1)
            if line:
                print("P: battle", line, flush=True)
                break
        time.sleep(1)
        for i in range(4):
            shot("vis-r9-battle-fixed-%d.png" % i)
            time.sleep(1.2)
            press("z", 0.8)
        shot("vis-r9-battle-fixed.png")
        time.sleep(1)
        cap.close_window(h)
        time.sleep(2)
        run.finish()
        print("P: done", flush=True)
    finally:
        restore()
        for n_ in (1, 2, 3):
            p = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n_)
            print("P: sha", n_, hashlib.sha256(open(p, "rb").read()).hexdigest()[:12], flush=True)

main()
