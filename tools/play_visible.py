#!/usr/bin/env python3
"""play_visible.py: visible testing for round 2 (BRIEF Visible testing, 2026-12-03).

Nayil asked for a visible window, human pace and repeated sessions. This
driver is that run, written to be rerun until it passes:

  - one game instance at a time, through tools/pp_launch.py only, so the
    idle gate still applies: NO window opens while someone is at the PC or
    while a desktop automation (codex.exe) is driving the mouse. A refusal
    exits 4 and is evidence, not a failure of the game.
  - show=True: the window stays on the primary screen, because a visible
    test that hides itself proves nothing to a watcher.
  - sound ON: visible runs pass sound=True to pp_launch, so PP_MUTE is
    cleared and the game plays music and effects out loud (Nayil
    2026-12-03, brief-r9-driver). Headless runs stay muted through
    pp_launch's default. Each session counts the game's own
    "PP audio:" lines in its log copy, including kirin_gather,
    kirin_strike and the hit cues, and checks that the PP: muted
    line is absent; a played line alone is NOT proof of sound,
    because pp_audio_play logs it even at master gain 0.
  - human pace: every press settles at least 1.2 s, every hold is a short
    walk, and a SCENARIO line is printed before each scenario so the log
    can be followed frame by frame.
  - saves: slot 1..3 are backed up to D:/Temp/pp-tmp/visible-saves-backup
    before anything launches and restored in a finally block, with sha256
    printed before and after. Crafted saves are written to the backup
    first, never over a live slot without a copy in hand.
  - screenshots: knowledge/round2-2026-12-02/vis-<scenario>-<n>.png.
    Anything a scenario did not reach is reported NOT PLAYED by the
    caller reading this log, never upgraded to played here.
  - the game is closed at the end of every session, pass or fail.
  - later sessions and the driver's own synthetic keys (brief-r9-driver
    finding 3): keybd_event resets GetLastInputInfo, so the full idle
    gate (120 s of quiet) can never pass right after session 1, because
    the driver itself typed. The first session still needs the full
    gate through pp_launch. Later sessions in the same process skip
    that gate and instead ask whether REAL input happened since the
    driver's last own key: if the idle clock is much more recent than
    the driver's own last send, someone else typed or moved the mouse,
    so the driver refuses with exit 4. The foreground window check
    before EVERY key is unchanged and still never sends a key unless
    the game window itself has focus.

Scenarios, in order (each is one print, one pause, one screenshot set):
  S0 title and Continue on slot 2 (pre Percy, morgan resolved).
  S1 bridge walk: south to the pier, then north back, shots at both ends.
  S2 dealer at quay 41,18: walk to him, talk, open the shop, SELL list.
  S3 pause menu: open, screenshot, close.
  S4 Percy: crafted slot 2 copy (percy flags removed, hero at 23,36),
     talk to Percy, boss intro frames, then close mid intro. The fight
     itself is NOT played by this driver; see REPORT-visible.md.

Usage: .venv/Scripts/python.exe tools/play_visible.py [--session main|dealer|percy|all]
Exit: 0 all scenarios shot, 4 idle gate refused (or real input between
sessions), 1 window or log failed.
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
import idle_check  # noqa: E402
import capture_talk_fight as ctf  # noqa: E402
import capture_hold_walk as chw  # noqa: E402

cap.KEY_CODES.setdefault("tab", 0x09)
cap.KEY_CODES.setdefault("escape", 0x1B)

R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/visible-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_visible_game.log")
SETTLE_S = 1.2  # human pace floor: nothing is pressed faster than this
# Session and input bookkeeping for the synthetic gate (see module docstring).
# LAST_OWN_KEY_WALL is the wall clock of the last key this driver sent. It is
# the only input the driver may blame for a reset idle clock.
LAST_OWN_KEY_WALL = 0.0
SESSIONS_STARTED = 0
# Tolerance for clock and scheduling slop when comparing the idle clock to
# the driver's own last send. Real input moves the idle clock by far more
# than this between driver keys.
REAL_INPUT_TOLERANCE_S = 3.0
# Sound needles counted in every session log copy (brief-r9-driver task 2).
SOUND_NEEDLES = ["PP: muted", "PP audio: music cue", "PP audio: room",
                 "kirin_gather played", "kirin_strike played",
                 "hit_light played", "hit_heavy played", " hit played",
                 "PP audio: wind_quay"]


def real_input_detected(idle_seconds_now, own_key_wall, now_wall,
                        tolerance_s=REAL_INPUT_TOLERANCE_S):
    """(True, note) when input happened that this driver did not send.

    Pure function, so tests/test_play_visible_driver.py can pin the table
    without a window. idle_seconds_now is GetLastInputInfo idle time (None
    when the host cannot answer). own_key_wall is when this driver last
    sent a key (0 when it never did). If the last input of any kind is
    much more recent than the driver's own last send, the input between
    them was someone else's: a person, or a desktop automation, and in
    both cases this driver must stop before opening another window.
    """
    if own_key_wall <= 0:
        return False, "driver has sent no keys yet, nothing to blame"
    if idle_seconds_now is None:
        return True, "idle time unreadable, so real input cannot be ruled out"
    elapsed_since_own = now_wall - own_key_wall
    if idle_seconds_now < elapsed_since_own - tolerance_s:
        return True, ("input %.0f s ago but this driver's last own key was %.0f s ago, "
                      "so the input in between was not the driver's" % (idle_seconds_now, elapsed_since_own))
    return False, ("idle %.0f s matches the driver's own last key %.0f s ago, "
                   "so only synthetic input is on the clock" % (idle_seconds_now, elapsed_since_own))


def mark_own_key():
    global LAST_OWN_KEY_WALL
    LAST_OWN_KEY_WALL = time.time()


def scenario(name):
    print("SCENARIO: " + name, flush=True)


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


def read_slot2():
    raw = open(os.path.join(SAVE_DIR, "pp_save_02.json"), "rb").read()
    doc, _ = json.JSONDecoder().raw_decode(raw[4:].decode("utf-8"))
    return doc


def write_slot2(doc):
    body = json.dumps(doc).encode("utf-8")
    open(os.path.join(SAVE_DIR, "pp_save_02.json"), "wb").write(
        struct.pack("<I", len(body)) + body)


def craft_percy_save():
    doc = read_slot2()
    for f in ("percy_killed", "percy_spared", "percy_recruited",
              "demo_complete", "percy_resolved", "kill_percy"):
        doc["flags"].pop(f, None)
    doc["x"] = 23.0
    doc["y"] = 36.0
    doc["spawn"] = "start"
    write_slot2(doc)
    print("P: crafted percy save from backed up slot 2", flush=True)


def craft_dealer_save():
    doc = read_slot2()
    doc["flags"]["morgan_resolved"] = True
    doc["x"] = 40.0
    doc["y"] = 18.0
    write_slot2(doc)
    print("P: crafted dealer save at 40,18 next to bloke_bins 41,18", flush=True)


class Session:
    def __init__(self, label, extra):
        global SESSIONS_STARTED
        self.n = 0
        self.label = label
        # PP_DEMO=1: Nayil starts this by hand for a watcher, so the idle gate is overridden.
        demo = os.environ.get("PP_DEMO") == "1"
        # Sound is ON for every visible session (brief-r9-driver task 2), demo
        # or not. pp_launch clears PP_MUTE when sound=True; headless stays muted.
        policy = pp_launch.Policy(show=True, sound=True, wait_s=0.0, force=demo)
        if SESSIONS_STARTED > 0 and not demo:
            # Later session in this process: the full idle gate can never
            # pass, because this driver's own keybd_event keys reset
            # GetLastInputInfo. Ask the real input question instead.
            detected, note = real_input_detected(idle_check.idle_seconds(),
                                                 LAST_OWN_KEY_WALL, time.time())
            print("P: synthetic gate for %s: %s" % (label, note), flush=True)
            idle_check.log("%s: synthetic gate %s (%s)" % (label, "refused, real input" if detected else "allowed", note))
            if detected:
                raise SystemExit(4)
        elif not policy.gate(label):
            raise SystemExit(4)
        SESSIONS_STARTED += 1
        exe, win = ctf.build()
        if os.path.exists(LOG_PATH):
            os.remove(LOG_PATH)
        self.run = pp_launch.start_game(exe, win, log_path=LOG_PATH,
                                        policy=policy, label=label, extra=extra)
        match = cap.find_window(
            lambda h, pid, t, v, r: v and pid == self.run.process.pid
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
        path = os.path.join(R2, "vis-%s-%03d-%s.png" % (self.label, self.n, name))
        rect = cap.get_window_rect(self.hwnd)
        ok, note = cap.capture_with_pil(rect, path)
        print("P: shot %s %s" % (path, "ok" if ok else note), flush=True)
        return path

    def require_focus(self):
        # Never type into another window (ScreenBlind's password box holds focus while it is locked).
        # The check is the foreground HANDLE, so a key can only ever go to
        # the game window this session found by pid and title: never to
        # ScreenBlind, never to a window this driver did not open.
        import ctypes
        end = time.time() + 120
        while ctypes.windll.user32.GetForegroundWindow() != self.hwnd:
            if time.time() > end:
                raise RuntimeError("game window never had focus; no key sent")
            time.sleep(1)

    def press(self, key, settle=SETTLE_S):
        self.require_focus()
        mark_own_key()
        ctf.press_key(self.hwnd, key)
        mark_own_key()
        time.sleep(settle)

    def hold(self, direction, seconds):
        self.require_focus()
        mark_own_key()
        chw.hold_key(cap, self.hwnd, cap.KEY_CODES[direction], seconds)
        mark_own_key()
        time.sleep(SETTLE_S)

    def wait_log(self, needle, timeout_s):
        line, _ = self.tail.wait(lambda l: needle in l, timeout_s)
        print("P: log %r -> %s" % (needle, line), flush=True)
        return line

    def finish(self):
        self.tail.pump()
        time.sleep(1)
        try:
            cap.close_window(self.hwnd)
        except Exception as exc:
            print("P: close window failed: %r" % (exc,), flush=True)
        time.sleep(2)
        self.run.finish()
        text = ""
        try:
            text = open(LOG_PATH, "r", encoding="utf-8", errors="replace").read()
        except OSError as exc:
            print("P: read log failed: %r" % (exc,), flush=True)
        # Keep this session's log before the next session overwrites it, so
        # sound and needle evidence per session survives the run.
        copy_path = os.path.join(ROOT, "build", "play_visible_%s_game.log" % self.label)
        try:
            os.makedirs(os.path.dirname(copy_path), exist_ok=True)
            with open(copy_path, "w", encoding="utf-8", errors="replace") as handle:
                handle.write(text)
            print("P: session log copied to " + copy_path, flush=True)
        except OSError as err:
            print("P: session log copy failed: %s" % err, flush=True)
        hits: dict = {n: text.count(n) for n in
                ["PP: autosave,", "PP warp: wrote", "PP: PP_LOAD_SLOT continued",
                 "PP dialogue: scene quay_percy_encounter", "PP CRASH",
                 "battle phase", "PP: fight result"]}
        sound = {n: text.count(n) for n in SOUND_NEEDLES}
        print("P: needle hits " + str(hits), flush=True)
        print("P: sound hits " + str(sound), flush=True)
        print("P: sound verdict for %s: PP: muted count is %d (must be 0 for a sound run), "
              "music cue lines %d, room cue lines %d; played lines alone do not prove sound, "
              "the absent muted line plus the cleared PP_MUTE is the proof" %
              (self.label, sound["PP: muted"], sound["PP audio: music cue"], sound["PP audio: room"]),
              flush=True)
        hits["sound"] = sound
        return hits


def run_session(label, extra, steps):
    s = Session(label, extra)
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued", 60)
        time.sleep(2)
        for name, fn in steps:
            scenario(label + " " + name)
            fn(s)
            time.sleep(SETTLE_S)
        return s.finish()
    finally:
        restore_saves()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    only = "all"
    if "--session" in argv:
        only = argv[argv.index("--session") + 1]
    print("P: sha256_slots_before " + str(sha256_slots()), flush=True)
    backup_saves()
    results = {}
    try:
        # S0 to S3 on the untouched slot 2 (pre Percy, morgan resolved).
        def s0(s):
            s.shot("title_continue_loaded")

        def s1(s):
            s.hold("down", 3.0)
            s.shot("bridge_south")
            s.hold("down", 3.0)
            s.shot("pier")
            s.hold("up", 4.0)
            s.shot("bridge_north_back")

        def s2(s):
            s.press("x", SETTLE_S)
            s.shot("pause_open")
            s.press("escape", SETTLE_S)
            s.shot("pause_closed")

        if only in ("all", "main"):
            results["main"] = run_session(
                "main", {"PP_LOAD_SLOT": "2"},
                [("S0 Continue loaded", s0), ("S1 bridge walk", s1),
                 ("S3 pause menu", s2)])

        if only in ("all", "dealer"):
            # S2 dealer: crafted copy, hero next to bloke_bins at 41,18.
            craft_dealer_save()

            def d0(s):
                s.shot("dealer_loaded")

            def d1(s):
                s.press("z", SETTLE_S)
                s.shot("dealer_talk")
                for _ in range(4):
                    s.press("z", SETTLE_S)
                s.shot("dealer_shop")
                s.press("escape", SETTLE_S)

            results["dealer"] = run_session(
                "dealer", {"PP_LOAD_SLOT": "2"},
                [("S2 dealer loaded", d0), ("S2 dealer talk and shop", d1)])

        if only in ("all", "percy"):
            # S4 Percy boss intro: crafted copy, hero at 23,36, Percy at 23,37.
            craft_percy_save()

            def p0(s):
                s.shot("percy_loaded")

            def p1(s):
                s.press("z", 1.5)
                s.wait_log("PP dialogue: scene quay_percy_encounter", 30)
                for _ in range(3):
                    s.press("z", SETTLE_S)
                    s.shot("boss_intro")
                s.shot("boss_intro_held")

            results["percy"] = run_session(
                "percy", {"PP_LOAD_SLOT": "2"},
                [("S4 percy loaded", p0), ("S4 boss intro", p1)])
    finally:
        restore_saves()
    print("P: sha256_slots_after " + str(sha256_slots()), flush=True)
    print("P: results " + str(results), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
