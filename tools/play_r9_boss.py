#!/usr/bin/env python3
"""play_r9_boss.py: capture the Percy boss intro v2 frames, real in-game shots."""
import os, sys, time, hashlib, shutil, json, struct
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
import capture_title as cap, pp_launch, capture_talk_fight as ctf
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/r8-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_r9_boss.log")

def restore():
    for n in (1, 2, 3):
        src = os.path.join(BACKUP, "pp_save_0%d.json" % n)
        dst = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        if os.path.isfile(src):
            shutil.copyfile(src, dst)

def craft():
    p = os.path.join(SAVE_DIR, "pp_save_02.json")
    raw = open(p, "rb").read()
    doc = json.loads(raw[4:].decode())
    for f in ("percy_killed", "percy_spared", "percy_recruited", "demo_complete", "percy_resolved", "kill_percy"):
        doc["flags"].pop(f, None)
    doc["x"] = 23.0
    doc["y"] = 36.0
    body = json.dumps(doc).encode()
    open(p, "wb").write(struct.pack("<I", len(body)) + body)

def main():
    restore()
    print("P: sha before", [hashlib.sha256(open(os.path.join(SAVE_DIR, "pp_save_0%d.json" % n), "rb").read()).hexdigest()[:12] for n in (1, 2, 3)], flush=True)
    craft()
    try:
        policy = pp_launch.Policy(show=False, sound=False, wait_s=600.0, force=False)
        if not policy.gate("r9boss"):
            print("P: gate blocked", flush=True)
            return 1
        exe, win = ctf.build()
        if os.path.exists(LOG_PATH):
            os.remove(LOG_PATH)
        run = pp_launch.start_game(exe, win, log_path=LOG_PATH, policy=policy, label="r9boss", extra={"PP_LOAD_SLOT": "2"})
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
        def press(k, s=1.2):
            cap.ensure_key_focus(h)
            ctf.press_key(h, k)
            time.sleep(s)
        press("z", 1.5)
        tail.wait(lambda l: "quay_percy_encounter" in l, 30)
        print("P: scene started", flush=True)
        for i in range(8):
            press("z", 1.6)
            line, _ = tail.wait(lambda l: "encounter start percy" in l, 2)
            if line:
                print("P: encounter", line, flush=True)
                break
        time.sleep(1.0)
        shot("r8-boss-intro-v2-1.png")
        time.sleep(1.5)
        shot("r8-boss-intro-v2-2.png")
        press("z", 1.0)
        time.sleep(1.0)
        shot("r8-boss-intro-v2-3.png")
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
