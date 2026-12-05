#!/usr/bin/env python3
"""play_r15_face2.py: guarded in-game capture of dialogue facing.

Crafts slot 2 at (22,36) on southampton_town_quay, faces Percy at
(23,37) area, presses Z to talk, captures r15-face2-1..3.png.
Saves: backup first, restore in finally, sha256 printed.
Every key goes through cap.ensure_key_focus. Sound on.
"""
import os
import sys
import time

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import play_r14_verify as r14  # noqa: E402


def main():
    print("P: sha256 before " + str(r14.sha256_slots()), flush=True)
    r14.backup_saves()
    try:
        r14.craft_save(22, 36)
        s = r14.Session("r15face2", {"PP_LOAD_SLOT": "2"})
        try:
            s.wait_log("PP_LOAD_SLOT continued", 60)
            time.sleep(4)
            s.hold("right", 0.5)
            s.shot("r15-face2-before.png")
            s.press("z", 1.5)
            s.shot("r15-face2-1.png")
            s.press("z", 1.5)
            s.shot("r15-face2-2.png")
            s.press("z", 1.5)
            s.shot("r15-face2-3.png")
            s.finish()
        finally:
            r14.restore_saves()
    finally:
        r14.restore_saves()
    print("P: sha256 after " + str(r14.sha256_slots()), flush=True)
    print("P: done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
