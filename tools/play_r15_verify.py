#!/usr/bin/env python3
"""play_r15_verify.py: guarded in-game verification for Round 15.

Captures, through the repo guarded drivers (foreground window checked before
every key, saves backed up and restored, window on the second screen):
- r15-percy-ow-1..4.png: Percy overworld in the four directions (Nayil: chopped)
- r15-talk-face.png: NPC and hero facing each other mid talk
- r15-transition-1..6.png: boss intro dialogue typing, last page, wipe, battle
- r15-percy-battle.png: Percy battle sprite with trident and flintlock

Saves: backup first, restore in finally, sha256 printed before and after.
Every key goes through cap.ensure_key_focus. One game instance at a time.
Run with sound=True (PP_MUTE cleared) so the game log proves music played.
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
import play_r14_verify as r14  # noqa: E402

R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
LOG_PATH = os.path.join(ROOT, "build", "play_r15_verify.log")


def phase_percy_ow():
    r14.craft_save(20, 36)
    s = r14.Session("r15ow", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.shot("r15-percy-ow-start.png")
        # Walk toward Percy at (23,37) area and capture from four sides.
        s.hold("right", 0.8)
        s.shot("r15-percy-ow-1.png")
        s.hold("left", 0.8)
        s.shot("r15-percy-ow-2.png")
        s.hold("up", 0.6)
        s.shot("r15-percy-ow-3.png")
        s.hold("down", 0.6)
        s.shot("r15-percy-ow-4.png")
        return s.finish()
    finally:
        r14.restore_saves()


def phase_talk_face():
    r14.craft_save(20, 36)
    s = r14.Session("r15face", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.hold("right", 1.2)
        s.press("z", 1.2)
        s.shot("r15-talk-face.png")
        s.press("z", 1.0)
        s.shot("r15-talk-face-2.png")
        return s.finish()
    finally:
        r14.restore_saves()


def phase_transition():
    r14.craft_save(23, 36)
    s = r14.Session("r15trans", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP_LOAD_SLOT continued", 60)
        time.sleep(4)
        s.shot("r15-transition-1-before.png")
        s.press("z", 1.5)
        s.wait_log("quay_percy_encounter", 30)
        for _ in range(2):
            s.press("z", 1.2)
        s.shot("r15-transition-2.png")
        time.sleep(1.0)
        s.shot("r15-transition-3.png")
        for _ in range(3):
            s.press("z", 1.2)
        s.shot("r15-transition-4.png")
        time.sleep(0.5)
        s.shot("r15-transition-5.png")
        for _ in range(4):
            s.press("z", 1.0)
        s.shot("r15-transition-6.png")
        time.sleep(1.0)
        s.shot("r15-percy-battle.png")
        return s.finish()
    finally:
        r14.restore_saves()


def main():
    print("P: sha256 before " + str(r14.sha256_slots()), flush=True)
    r14.backup_saves()
    try:
        phase_percy_ow()
        phase_talk_face()
        phase_transition()
    finally:
        r14.restore_saves()
    print("P: sha256 after " + str(r14.sha256_slots()), flush=True)
    print("P: done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
