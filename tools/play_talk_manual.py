#!/usr/bin/env python3
"""play_talk_manual.py: play the typed TALK box in the real build and take screenshots (MERCY lane 2026-11-28).

Starts the deck fight like capture_talk_fight.py, opens TALK, walks to SAY IT YOURSELF, then types each line given with
--lines ("a|b|c"; an empty item is an empty Enter, "<esc>" is Escape, "<tab>" is Tab, "<down>" is Down) and takes
screenshots of the 3x viewport after every stage into output\\talk_play\\<tag>_NN_<stage>.png.

    python tools\\play_talk_manual.py --tag before --lines "hello friend|you stupid fool|asdf qwer" --show --force

Idle gate: a scripted run takes the keyboard, so use --force only with the coordinator's say so.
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
import play_demo  # noqa: E402
import pp_launch  # noqa: E402
import capture_talk_fight as ctf  # noqa: E402
import capture_first_fight as fig  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(ROOT, "output", "talk_play")
cap.KEY_CODES.setdefault("tab", 0x09)
CHAR_KEYS = {" ": "space", ".": "period"}


def key(hwnd, name):
    return ctf.press_key(hwnd, name)


class Shots:
    def __init__(self, hwnd, tag):
        self.hwnd, self.tag, self.n = hwnd, tag, 0
        self.box = None
        self.rect = None

    def shot(self, stage):
        self.n += 1
        path = os.path.join(OUT, "%s_%02d_%s.png" % (self.tag, self.n, stage))
        rect = cap.get_window_rect(self.hwnd)
        ok, note = cap.capture_with_pil(rect, path)
        if not ok:
            print("P: shot failed %s" % note)
            return
        box, _score, _why = cap.viewport_box_and_score(path)
        if box is not None:
            im = Image.open(path)
            l, t, a, b = box
            if a > 700 and b > 700 and (a < l or b < t or (a - l) != 768):
                a, b = l + a, t + b  # an x, y, w, h box
            im.crop((l, t, a, b)).save(path)
        print("P: shot %s" % path)


def type_line(hwnd, text, gap):
    for ch in text:
        name = CHAR_KEYS.get(ch, ch.lower())
        key(hwnd, name)
        time.sleep(gap)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="run")
    ap.add_argument("--lines", default="hello friend")
    ap.add_argument("--gap", type=float, default=0.12)
    pp_launch.add_launch_flags(ap)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    policy = pp_launch.policy_from_args(args)
    if not policy.gate("talk manual play"):
        return pp_launch.EXIT_REFUSED
    exe_path, win_path = ctf.build()
    log = os.path.join(ROOT, "build", "talk_manual_game.log")
    if os.path.exists(log):
        os.remove(log)
    run = pp_launch.start_game(exe_path, win_path, log_path=log, policy=policy, label="talk manual play", extra={"PP_WARP": "ship_small"})
    cap.start_watchdog(run.process, 420.0)
    try:
        match = cap.find_window(lambda h, pid, title, vis, rect: vis and pid == run.process.pid
                                and cap.GAME_WINDOW_TITLE.lower() in title.lower(), timeout_s=25.0)
        if match is None:
            print("P: no window")
            return 1
        hwnd = match[0]
        policy.place(hwnd, cap.get_window_rect(hwnd))
        time.sleep(2.5)
        cap.ensure_key_focus(hwnd)
        shots = Shots(hwnd, args.tag)
        tail = ctf.LogTail(log)
        started = time.monotonic()
        for at_s, k in ctf.TITLE_LEG:
            now = time.monotonic() - started
            if now < at_s:
                time.sleep(at_s - now)
            key(hwnd, k)
        line, _ = tail.wait(lambda l: l.startswith("PP: autosave,"), ctf.WALK_TIMEOUT_S)
        if not line:
            print("P: never reached the deck")
            return 1
        trig = None
        for _ in range(ctf.WALK_TRIES):
            key(hwnd, "right")
            time.sleep(ctf.KEY_GAP_S)
            key(hwnd, "z")
            trig, _ = tail.wait(lambda l: l.startswith("PP: battle start"), ctf.WALK_RETRY_S)
            if trig:
                break
        if not trig:
            print("P: no battle")
            return 1
        labels = fig.command_labels()
        talk_slot = labels.index("TALK")
        count = len(labels)
        menu_line, _ = tail.wait(lambda l: ctf.parse_menu(l) is not None, ctf.MENU_TIMEOUT_S)
        cue = ctf.parse_menu(menu_line) if menu_line else None
        if cue is None:
            print("P: no menu")
            return 1
        items = args.lines.split("|")
        opened_once = False
        for idx, item in enumerate(items):
            if not opened_once or item == "<reopen>":
                pass
            # Open the box: TALK, then the panel's last entry.
            downs = ((talk_slot // 2) - (cue["cursor"] // 2)) % 3  # two columns, row major (2026-11-25 menu)
            for _ in range(downs):
                key(hwnd, "down")
                time.sleep(ctf.KEY_GAP_S)
            time.sleep(1.0)
            if idx == 0:
                shots.shot("command_menu")
            key(hwnd, "z")
            opened, _ = tail.wait(lambda l: ctf.parse_open(l) is not None, ctf.PANEL_TIMEOUT_S)
            if not opened:
                print("P: panel did not open")
                return 1
            time.sleep(1.0)
            if idx == 0:
                shots.shot("talk_panel")
            for _ in range(max(0, int(ctf.parse_open(opened)["options"]) - 1)):
                key(hwnd, "down")
                time.sleep(ctf.KEY_GAP_S)
            time.sleep(0.6)
            live = None
            for _ in range(ctf.PICK_TRIES):
                key(hwnd, "z")
                live, _ = tail.wait(lambda l: (ctf.parse_pick(l) or {}).get("effect") == "live", ctf.PICK_RETRY_S)
                if live:
                    break
            if not live:
                print("P: box did not open (tries spent?)")
                shots.shot("box_refused")
                return 1
            tail.wait(lambda l: l.startswith("PP: talk live open"), 5.0)
            time.sleep(0.5)
            shots.shot("box_empty")
            # The scripted part: sub items separated by "~" run inside one open box.
            for part in item.split("~"):
                if part == "<esc>":
                    key(hwnd, "escape")
                    time.sleep(0.8)
                    shots.shot("after_esc")
                    break
                if part == "<tab>":
                    key(hwnd, "tab")
                    time.sleep(0.4)
                    shots.shot("after_tab")
                    continue
                if part == "<empty>":
                    key(hwnd, "enter")
                    time.sleep(0.6)
                    shots.shot("after_enter_empty")
                    continue
                if part == "<enter>":
                    key(hwnd, "enter")
                    ans, _ = tail.wait(lambda l: l.startswith("PP: talk live answer"), 4.0)
                    print("P: %s" % ans)
                    for delay, stage in ((0.5, "reply_a"), (1.5, "reply_b"), (2.5, "reply_c")):
                        time.sleep(delay)
                        shots.shot(stage)
                    continue
                if part == "<back>":
                    for _ in range(3):
                        key(hwnd, "backspace")
                        time.sleep(0.1)
                    shots.shot("after_backspace")
                    continue
                type_line(hwnd, part, args.gap)
                time.sleep(0.4)
                shots.shot("typed")
                key(hwnd, "enter")
                time.sleep(0.5)
                shots.shot("wait")
                ans, _ = tail.wait(lambda l: l.startswith("PP: talk live answer"), 4.0)
                print("P: %s" % ans)
                if ans is None:
                    time.sleep(0.5)
                    shots.shot("no_answer_refused")
                    return 0
                for delay, stage in ((0.5, "reply_a"), (1.5, "reply_b"), (2.5, "reply_c")):
                    time.sleep(delay)
                    shots.shot(stage)
            menu_line, _ = tail.wait(lambda l: ctf.parse_menu(l) is not None, ctf.TURN_TIMEOUT_S)
            cue = ctf.parse_menu(menu_line) if menu_line else None
            if cue is None:
                print("P: menu did not return (fight over?)")
                shots.shot("end")
                break
            time.sleep(0.8)
            shots.shot("menu_after")
        return 0
    finally:
        try:
            cap.close_window(hwnd)
        except Exception:  # gate: ok best effort close
            pass
        time.sleep(2.0)
        run.finish()


if __name__ == "__main__":
    sys.exit(main())
