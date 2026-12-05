#!/usr/bin/env python3
"""play_r15_big.py: guarded in-game capture of Percy as a large enemy.

Crafts slot 2 at (23,36) on southampton_town_quay with percy flags cleared,
walks into the quay_percy_encounter, steps through the boss intro stance
with PRESS Z, then keeps pressing Z into the battle menu and captures the
battle screen where pp_battle_draw_enemy_big draws percy_big (64x80).
Frames: r15-big-stance.png, r15-big-battle-1..6.png.
Saves: backup first, restore in finally, sha256 printed before and after.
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
        r14.craft_save(23, 36)
        s = r14.Session("r15big", {"PP_LOAD_SLOT": "2"})
        try:
            s.wait_log("PP_LOAD_SLOT continued", 60)
            time.sleep(4)
            s.shot("r15-big-before.png")
            s.press("z", 1.5)
            s.wait_log("quay_percy_encounter", 30)
            for _ in range(2):
                s.press("z", 1.2)
            for _ in range(3):
                s.press("z", 1.2)
            s.shot("r15-big-stance.png")
            # PRESS Z past the stance, into the battle menu proper.
            # Text crawl eats early presses, so settle longer and press more.
            for i in range(14):
                s.press("z", 1.6)
                s.shot("r15-big-battle-%d.png" % (i + 1))
                time.sleep(0.6)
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
