#!/usr/bin/env python3
"""play_r2_all.py: round 3 scripted playtest driver (brief-r3-playtest).

Builds on tools/play_*.py primitives: capture_title window and key handling,
pp_launch launch policy, capture_talk_fight build and LogTail, capture_hold_walk
direction holds. Launches the built game with a COPY of a save slot (backed up
to D:/Temp/pp-tmp/r3-saves-backup and restored after every phase), captures
screenshots into D:/Temp/pp-tmp/r3-frames/, and prints the game's own log
needles as evidence. Anything not seen on screen or in the log is NOT PLAYED.

Usage: .venv/Scripts/python.exe tools/play_r2_all.py [--phase A|B|C|ALL]
Launches respect the idle gate through pp_launch (no --force).
"""
import argparse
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

cap.KEY_CODES.setdefault("tab", 0x09)
cap.KEY_CODES.setdefault("escape", 0x1B)

FRAMES = "D:/Temp/pp-tmp/r3-frames"
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/r3-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_r2_all_game.log")

NEEDLES = [
    "PP: muted",
    "PP: PP_LOAD_SLOT continued slot",
    "PP: autosave,",
    "PP: hud ",
    "PP: pause menu open",
    "PP: shop open,",
    "PP: shop sold ",
    "PP: shop bought ",
    "PP dialogue: fight_ask with",
    "PP: battle start ",
    "PP: battle menu, turn",
    "PP: command ",
    "PP: fight result ",
    "PP: battle outcome ",
    "PP: police spawn heat ",
    "PP: police battle over ",
    "PP: NPC spared clean",
    "PP: NPC taken to hospital by the NHS",
    "PP: Percy mysteriously healed after the spare",
    "PP: storm enemy spared and gone ",
    "PP: talk open,",
    "PP: talk pick,",
    "PP: talk shown,",
    "PP: equipped ",
    "PP: equip swap ",
    "PP: dialogue: ",
    "PP: encounter start ",
    "PP: Master Bolt",
    "PP: save star,",
    "PP: blocked move to",
    "PP dialogue: scene ",
    "PP: battle outcome ",
    "PP: drop granted ",
    "PP: fight result ",
    "PP: command ",
    "PP: talk shown,",
    "PP warp: wrote",
    "PP: police battle over ",
    "bolt",
    "Master Bolt",
    "Sky Splitter",
]


def restore_saves():
    for n in (1, 2, 3):
        src = os.path.join(BACKUP, "pp_save_0%d.json" % n)
        dst = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        if os.path.isfile(src):
            shutil.copyfile(src, dst)
    print("P: saves restored from backup", flush=True)


class Session:
    def __init__(self, label, extra):
        self.n = 0
        self.label = label
        policy = pp_launch.Policy(show=False, sound=False, wait_s=0.0, force=False)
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
        except Exception:  # best effort close
            pass
        time.sleep(2)
        self.run.finish()
        hits = {}
        text = ""
        try:
            with open(LOG_PATH, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            pass
        for needle in NEEDLES:
            hits[needle] = text.count(needle)
        print("P: needle hits " + str(hits), flush=True)
        out = os.path.join(FRAMES, self.label + "_needles.txt")
        with open(out, "w", encoding="utf-8") as fh:
            for needle, count in hits.items():
                fh.write("%d %s\n" % (count, needle))
        return hits


def phase_a():
    """Load copied slot 1 on the quay: HUD, pause menu, walk, talk."""
    restore_saves()
    s = Session("phaseA", {"PP_LOAD_SLOT": "1"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        time.sleep(3)
        s.shot("hud_overworld")
        s.press("tab", 1.0)
        s.wait_log("PP: pause menu open", 10)
        s.shot("pause_menu")
        s.press("tab", 0.8)
        s.shot("pause_closed")
        s.hold("up", 1.0)
        s.hold("left", 1.0)
        s.hold("down", 1.0)
        s.hold("right", 1.0)
        s.shot("walked")
        s.press("z", 1.0)
        s.shot("confirm")
        return s.finish()
    finally:
        restore_saves()


def phase_b():
    """Warp to quay start, new game: walk to Morgan, fight ask."""
    restore_saves()
    s = Session("phaseB", {"PP_WARP": "southampton_town_quay:start"})
    try:
        for at_s, key in ctf.TITLE_LEG:
            time.sleep(1.5)
            s.press(key, 0.8)
        s.shot("title_after_legs")
        s.press("left", 0.8)
        s.shot("overwrite_moved")
        s.press("z", 1.0)
        s.shot("overwrite_answered")
        for _ in range(4):
            s.press("z", 1.2)
        s.wait_log("PP: autosave,", 60)
        s.shot("quay_start")
        s.hold("left", 2.4)
        s.hold("down", 1.1)
        s.shot("toward_morgan")
        s.hold("left", 0.6)
        s.hold("up", 0.4)
        s.press("z", 1.5)
        s.shot("talk_morgan")
        for _ in range(6):
            s.press("z", 0.9)
        s.shot("talk_morgan_pages")
        return s.finish()
    finally:
        restore_saves()


def phase_c():
    """Load copied slot 2: police heat and a pause attempt."""
    restore_saves()
    s = Session("phaseC", {"PP_LOAD_SLOT": "2"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP: police spawn heat ", 30)
        time.sleep(2)
        s.shot("slot2_quay")
        s.press("tab", 1.0)
        s.shot("pause_slot2")
        s.press("tab", 0.8)
        s.hold("up", 1.5)
        s.hold("right", 1.0)
        s.shot("walked")
        s.press("z", 1.0)
        s.shot("confirm")
        return s.finish()
    finally:
        restore_saves()


def phase_d():
    """Load copied slot 1 (23,34): walk south to Percy at 23,37 and talk."""
    restore_saves()
    s = Session("phaseD", {"PP_LOAD_SLOT": "1"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        time.sleep(3)
        s.shot("slot1_start")
        s.hold("down", 0.5)
        s.shot("south1")
        s.hold("down", 0.5)
        s.shot("south2")
        s.hold("up", 2.0)
        s.shot("north")
        s.hold("up", 0.3)
        s.press("z", 1.5)
        s.shot("talk_percy")
        for _ in range(8):
            s.press("z", 1.0)
        s.shot("percy_pages")
        s.hold("up", 0.3)
        s.press("z", 1.5)
        s.shot("talk_percy2")
        for _ in range(4):
            s.press("z", 1.0)
        return s.finish()
    finally:
        restore_saves()


def sha256_slots():
    out = {}
    for n in (1, 2, 3):
        p = os.path.join(SAVE_DIR, "pp_save_0%d.json" % n)
        try:
            out[n] = hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
        except OSError:
            out[n] = "missing"
    return out


LABELS = None


def battle_labels():
    global LABELS
    if LABELS is None:
        import capture_first_fight as fig
        LABELS = fig.command_labels()
    return LABELS


def move_cursor(s, from_slot, to_slot):
    downs = (to_slot - from_slot) % len(battle_labels())
    for _ in range(downs):
        s.press("down", 0.35)
    return downs


def wait_menu(s, timeout_s=90):
    line, _ = s.tail.wait(lambda l: ctf.parse_menu(l) is not None, timeout_s)
    print("P: menu -> %s" % line, flush=True)
    return ctf.parse_menu(line) if line else None


def select_command(s, cue, slot):
    move_cursor(s, cue["cursor"], slot)
    time.sleep(0.8)
    s.press("z", 0.8)


def walk_tiles(s, direction, count, gap=0.35):
    for _ in range(count):
        s.press(direction, gap)


def page_dialogue(s, pages=8, gap=1.0):
    for _ in range(pages):
        s.press("z", gap)


def drive_battle(s, mode="kill", max_turns=20, shot_prefix=None):
    """Drive one battle. One combined wait for menu or result, so no line is ever skipped."""
    labels = battle_labels()
    fight_slot = labels.index("FIGHT")
    talk_slot = labels.index("TALK")
    spare_slot = labels.index("SPARE")
    equip_slot = labels.index("EQUIP") if "EQUIP" in labels else None
    talks_done = 0
    turn = 0
    while turn < max_turns:
        line, _ = s.tail.wait(lambda l: ctf.parse_menu(l) is not None or ctf.parse_result(l) is not None, 90)
        if not line:
            print("P: no menu or result, battle drive stops", flush=True)
            return None
        result = ctf.parse_result(line)
        if result:
            print("P: result -> %s" % line, flush=True)
            s.shot("%s_result_%s" % (shot_prefix or "battle", result["outcome"]))
            time.sleep(6)
            s.press("z", 1.0)
            time.sleep(2)
            s.press("z", 1.0)
            return result
        cue = ctf.parse_menu(line)
        turn += 1
        s.shot("%s_menu_t%d" % (shot_prefix or "battle", turn))
        if mode == "kill" or (mode == "spare" and turn == 1):
            select_command(s, cue, fight_slot)
        elif mode == "equip_first" and turn == 1 and equip_slot is not None:
            select_command(s, cue, equip_slot)
            time.sleep(2)
            s.shot("%s_equip" % (shot_prefix or "battle"))
            s.press("x", 0.8)
            time.sleep(1)
            continue
        elif mode == "spare" and talks_done < 3:
            select_command(s, cue, talk_slot)
            opened, _ = s.tail.wait(lambda l: ctf.parse_open(l) is not None, 15)
            print("P: talk open -> %s" % opened, flush=True)
            time.sleep(0.8)
            picked = None
            for _try in range(4):
                s.press("z", 0.8)
                picked, _w = s.tail.wait(lambda l: ctf.parse_pick(l) is not None or ctf.parse_result(l) is not None, 4)
                if picked:
                    break
            print("P: pick -> %s" % picked, flush=True)
            if picked and ctf.parse_result(picked):
                result = ctf.parse_result(picked)
                s.shot("%s_result_%s" % (shot_prefix or "battle", result["outcome"]))
                time.sleep(6)
                s.press("z", 1.0)
                return result
            talks_done += 1
            continue
        elif mode == "spare":
            select_command(s, cue, spare_slot)
        else:
            select_command(s, cue, fight_slot)
        # after a command the next menu or result arrives on its own; loop top waits for it
        continue
    print("P: battle drive hit max turns", flush=True)
    return None


def phase_e():
    """Slot 1, warp shots to shopkeeper tile west (26,9), face right, open shop, SELL."""
    restore_saves()
    s = Session("phaseE", {"PP_LOAD_SLOT": "1", "PP_WARP_SHOTS": "26,9"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.shot("shopkeeper_before")
        s.press("right", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        s.wait_log("PP: shop open,", 10)
        s.shot("shop_open_buy")
        s.press("right", 0.8)
        s.shot("shop_sell_mode")
        s.press("z", 1.2)
        s.wait_log("PP: shop sold ", 10)
        s.shot("shop_sold")
        s.press("x", 0.8)
        s.shot("shop_left")
        return s.finish()
    finally:
        restore_saves()


def phase_f():
    """Slot 2 (calm), warp shots to dealer west (40,18), face right, screenshot dealer, talk."""
    restore_saves()
    s = Session("phaseF", {"PP_LOAD_SLOT": "2", "PP_WARP_SHOTS": "40,18"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.shot("dealer_before")
        s.press("right", 0.6)
        time.sleep(0.5)
        s.shot("dealer_on_screen")
        s.press("z", 1.5)
        s.shot("dealer_talk")
        page_dialogue(s, 4, 0.9)
        s.shot("dealer_after")
        return s.finish()
    finally:
        restore_saves()


def phase_g():
    """Slot 1, warp shots to Morgan west (22,31), face right onto his tile, talk, scene dialogue, battle."""
    restore_saves()
    s = Session("phaseG", {"PP_LOAD_SLOT": "1", "PP_WARP_SHOTS": "22,31"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.shot("morgan_before")
        s.press("right", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        s.shot("morgan_scene_start")
        page_dialogue(s, 10, 1.0)
        s.shot("morgan_pages")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: morgan battle -> %s" % line, flush=True)
        result = drive_battle(s, "kill", 16, "morgan")
        s.shot("morgan_after_battle")
        page_dialogue(s, 6, 0.9)
        s.shot("morgan_end")
        return s.finish()
    finally:
        restore_saves()


def phase_h():
    """Deck sailor fight ask NO: new game warp ship_small, shots to (10,7), face right, talk, choose NO."""
    restore_saves()
    s = Session("phaseH", {"PP_WARP": "ship_small", "PP_WARP_SHOTS": "10,7"})
    try:
        for at_s, key in ctf.TITLE_LEG:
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
        s.shot("sailor_before")
        s.press("right", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        s.wait_log("PP dialogue: fight_ask with", 10)
        s.shot("sailor_ask")
        page_dialogue(s, 2, 1.0)
        s.shot("sailor_choice")
        s.press("down", 0.8)
        s.press("z", 1.5)
        page_dialogue(s, 3, 0.9)
        s.shot("sailor_no_done")
        return s.finish()
    finally:
        restore_saves()


def phase_i():
    """Deck sailor fight ask YES, then FIGHT once, TALK to spare (mercy after damage)."""
    restore_saves()
    s = Session("phaseI", {"PP_WARP": "ship_small", "PP_WARP_SHOTS": "10,7"})
    try:
        for at_s, key in ctf.TITLE_LEG:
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
        s.press("right", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        s.wait_log("PP dialogue: fight_ask with", 10)
        page_dialogue(s, 2, 1.0)
        s.shot("sailor_yes_choice")
        s.press("z", 1.5)
        page_dialogue(s, 2, 0.9)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 30)
        print("P: sailor battle -> %s" % line, flush=True)
        s.shot("sailor_battle_intro")
        result = drive_battle(s, "spare", 16, "pedspare")
        s.shot("ped_spare_result")
        page_dialogue(s, 6, 0.9)
        s.shot("ped_after_spare")
        return s.finish()
    finally:
        restore_saves()


def phase_j():
    """Slot 1 Percy: warp shots to (23,36) scene start, face down, talk, horizon/pre dialogue, boss intro, battle with equip and gun turns."""
    restore_saves()
    s = Session("phaseJ", {"PP_LOAD_SLOT": "1", "PP_WARP_SHOTS": "23,36"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.shot("percy_before")
        s.press("down", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        s.shot("percy_scene_start")
        page_dialogue(s, 12, 1.0)
        s.shot("percy_pages")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: percy battle -> %s" % line, flush=True)
        s.shot("percy_boss_intro")
        time.sleep(2)
        s.shot("percy_intro2")
        result = drive_battle(s, "equip_first", 8, "percy")
        s.shot("percy_after")
        page_dialogue(s, 6, 0.9)
        s.shot("percy_end")
        return s.finish()
    finally:
        restore_saves()


def phase_k():
    """Slot 1: spare Percy at pier, walk to pedestrian marker, YES kill, heat rises, police battle."""
    restore_saves()
    s = Session("phaseK", {"PP_LOAD_SLOT": "1", "PP_WARP_SHOTS": "23,36"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.press("down", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        page_dialogue(s, 12, 1.0)
        s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        result = drive_battle(s, "spare", 20, "police_percy")
        print("P: percy spare result %s" % result, flush=True)
        page_dialogue(s, 8, 0.9)
        s.shot("after_percy_spare")
        # walk west then north to pedestrian marker at (10,29)
        walk_tiles(s, "left", 13)
        walk_tiles(s, "up", 6)
        s.shot("at_ped_marker")
        line, _ = s.tail.wait(lambda l: "PP dialogue: fight_ask with" in l, 20)
        print("P: ped ask -> %s" % line, flush=True)
        if line:
            page_dialogue(s, 2, 1.0)
            s.shot("ped_choice_k")
            s.press("z", 1.5)
            page_dialogue(s, 2, 0.9)
            s.tail.wait(lambda l: l.startswith("PP: battle start"), 30)
            result = drive_battle(s, "kill", 20, "police_pre")
            print("P: ped kill result %s" % result, flush=True)
        s.shot("after_ped_kill")
        # walk to raise police spawn / contact
        for _ in range(6):
            s.press("right", 0.4)
            s.press("down", 0.4)
            s.press("left", 0.4)
            s.press("up", 0.4)
            line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start police_"), 5)
            print("P: police check -> %s" % line, flush=True)
            if line:
                break
        s.wait_log("PP: police spawn heat ", 20)
        s.shot("police_on_screen")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start police_"), 60)
        print("P: police battle -> %s" % line, flush=True)
        s.shot("police_battle_intro")
        result2 = drive_battle(s, "spare", 16, "police")
        s.shot("police_after")
        page_dialogue(s, 6, 0.9)
        return s.finish()
    finally:
        restore_saves()


def phase_l():
    """New game warp quay start, walk south killing 6 counted encounters for Master Bolt."""
    restore_saves()
    s = Session("phaseL", {"PP_WARP": "southampton_town_quay:start"})
    try:
        for at_s, key in ctf.TITLE_LEG:
            time.sleep(1.5)
            s.press(key, 0.8)
        s.shot("title_after_legs")
        s.press("left", 0.8)
        s.press("z", 1.0)
        for _ in range(4):
            s.press("z", 1.2)
        s.wait_log("PP: autosave,", 60)
        s.shot("quay_start")
        page_dialogue(s, 4, 0.9)
        s.shot("horizon_pages")
        # leg 1: down to gull at (24,9): from (24,1) down 8
        walk_tiles(s, "down", 8)
        s.shot("at_gull")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: L battle1 -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 16, "bolt_gull")
        s.shot("after_gull")
        # leg 2: left to x20 at y9, down to y17, right to x24
        walk_tiles(s, "left", 4)
        walk_tiles(s, "down", 8)
        walk_tiles(s, "right", 4)
        s.shot("at_knot_row")
        walk_tiles(s, "down", 4)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: L battle2 -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 16, "bolt_knot")
        s.shot("after_knot")
        # leg 3: down to y30, right to officer (25,30)
        walk_tiles(s, "down", 9)
        s.press("right", 0.6)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: L battle3 -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 16, "bolt_officer")
        s.shot("after_officer")
        # leg 4: right to wave (27,31): down 1, right 2
        walk_tiles(s, "down", 1)
        walk_tiles(s, "right", 2)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: L battle4 -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 16, "bolt_wave")
        s.shot("after_wave")
        # leg 5: left to Morgan west (22,31), step right onto his tile, talk
        walk_tiles(s, "left", 5)
        s.shot("at_morgan")
        s.press("right", 0.6)
        s.press("z", 1.5)
        page_dialogue(s, 10, 1.0)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: L battle5 morgan -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 20, "bolt_morgan")
        s.shot("after_morgan_boltcheck")
        page_dialogue(s, 6, 0.9)
        # leg 6: down through wind to rats (24,33)
        walk_tiles(s, "down", 3)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: L battle6 rats -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 20, "bolt_rats")
        s.shot("after_rats_boltcheck")
        page_dialogue(s, 8, 0.9)
        # leg 7: Percy at (23,37), talk from (23,36) facing down
        walk_tiles(s, "left", 1)
        walk_tiles(s, "down", 3)
        s.shot("at_percy_bolt")
        s.press("z", 1.5)
        page_dialogue(s, 12, 1.0)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: L battle7 percy -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 24, "bolt_percy")
        page_dialogue(s, 8, 0.9)
        s.shot("after_percy_bolt")
        # leg 8: dealer at (41,18) now calm: north to y19, east to x40, up, face right
        walk_tiles(s, "up", 17)
        walk_tiles(s, "right", 17)
        walk_tiles(s, "up", 1)
        s.press("right", 0.6)
        time.sleep(0.5)
        s.shot("dealer_after_calm")
        s.press("z", 1.5)
        s.shot("dealer_talk_after_calm")
        page_dialogue(s, 4, 0.9)
        s.shot("bolt_end")
        return s.finish()
    finally:
        restore_saves()


def phase_m():
    """New game: walk south, kill gull and knot and Morgan, spare Percy, kill a pedestrian, police battle."""
    restore_saves()
    s = Session("phaseM", {"PP_WARP": "southampton_town_quay:start"})
    try:
        for at_s, key in ctf.TITLE_LEG:
            time.sleep(1.5)
            s.press(key, 0.8)
        s.press("left", 0.8)
        s.press("z", 1.0)
        for _ in range(4):
            s.press("z", 1.2)
        s.wait_log("PP: autosave,", 60)
        page_dialogue(s, 4, 0.9)
        walk_tiles(s, "down", 8)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: M gull -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 16, "m_gull")
        walk_tiles(s, "left", 4)
        walk_tiles(s, "down", 8)
        walk_tiles(s, "right", 4)
        walk_tiles(s, "down", 4)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 20)
        print("P: M knot -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 16, "m_knot")
        walk_tiles(s, "down", 9)
        walk_tiles(s, "left", 2)
        walk_tiles(s, "down", 1)
        s.press("right", 0.6)
        s.press("z", 1.5)
        page_dialogue(s, 10, 1.0)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: M morgan -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 20, "m_morgan")
        page_dialogue(s, 6, 0.9)
        # Percy spare at (23,36) facing down
        walk_tiles(s, "down", 5)
        s.shot("m_at_percy")
        s.press("z", 1.5)
        page_dialogue(s, 12, 1.0)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: M percy -> %s" % line, flush=True)
        if line:
            drive_battle(s, "spare", 20, "m_percy")
        page_dialogue(s, 8, 0.9)
        s.shot("m_after_percy")
        # north through open wind to y19, west to x10, north to ped marker (10,9)
        walk_tiles(s, "up", 17)
        walk_tiles(s, "left", 13)
        walk_tiles(s, "up", 10)
        s.shot("m_at_ped")
        line, _ = s.tail.wait(lambda l: "PP dialogue: fight_ask with" in l, 20)
        print("P: M ped ask -> %s" % line, flush=True)
        if line:
            page_dialogue(s, 2, 1.0)
            s.shot("m_ped_choice")
            s.press("z", 1.5)
            page_dialogue(s, 2, 0.9)
            s.tail.wait(lambda l: l.startswith("PP: battle start"), 30)
            drive_battle(s, "kill", 20, "m_ped")
        s.shot("m_after_ped_kill")
        for _ in range(6):
            s.press("right", 0.4)
            s.press("down", 0.4)
            s.press("left", 0.4)
            s.press("up", 0.4)
            line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start police_"), 5)
            print("P: M police check -> %s" % line, flush=True)
            if line:
                break
        s.wait_log("PP: police spawn heat ", 20)
        s.shot("m_police_screen")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start police_"), 60)
        print("P: M police battle -> %s" % line, flush=True)
        if line:
            s.shot("m_police_intro")
            drive_battle(s, "spare", 16, "m_police")
        page_dialogue(s, 6, 0.9)
        s.shot("m_end")
        return s.finish()
    finally:
        restore_saves()


def save_star(s, legs):
    """Walk to a save star, talk, YES, wait for the save line."""
    for direction, count in legs:
        walk_tiles(s, direction, count)
    s.shot("at_save_star")
    s.press("z", 1.5)
    page_dialogue(s, 2, 1.0)
    s.press("z", 1.5)
    line, _ = s.tail.wait(lambda l: "PP: save star," in l, 15)
    print("P: save star -> %s" % line, flush=True)
    page_dialogue(s, 2, 0.9)
    s.shot("saved")


def bolt_kill_phase(label, shots, step_key, save_legs=None, extra_slot="1"):
    """One counted kill on the accumulating slot. No restore at start; caller restores at the very end."""
    s = Session(label, {"PP_LOAD_SLOT": extra_slot, "PP_WARP_SHOTS": shots})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.shot("before")
        if step_key:
            s.press(step_key, 0.8)
            time.sleep(1)
        s.shot("stepped")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 30)
        print("P: %s battle -> %s" % (label, line), flush=True)
        if line:
            drive_battle(s, "kill", 20, label.lower())
        page_dialogue(s, 6, 0.9)
        if save_legs:
            save_star(s, save_legs)
        s.shot("after")
        return s.finish()
    finally:
        pass


def phase_n1():
    return bolt_kill_phase("phaseN1", "24,8", "down", [("up", 4), ("right", 2)])


def phase_n2():
    return bolt_kill_phase("phaseN2", "24,20", "down", [("down", 8), ("left", 3)])


def phase_n3():
    return bolt_kill_phase("phaseN3", "24,30", "right", [("left", 4), ("up", 1)])


def phase_n4():
    return bolt_kill_phase("phaseN4", "26,31", "right", [("left", 6), ("up", 2)])


def phase_n5():
    """Morgan kill: shots west of Morgan, step right onto his tile, talk."""
    s = Session("phaseN5", {"PP_LOAD_SLOT": "1", "PP_WARP_SHOTS": "22,31"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.press("right", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        page_dialogue(s, 10, 1.0)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: N5 morgan -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 20, "n5morgan")
        page_dialogue(s, 6, 0.9)
        save_star(s, [("left", 2), ("up", 2)])
        s.shot("after")
        return s.finish()
    finally:
        pass


def phase_n6():
    """Rats kill last, after Morgan: shots at wind tile north approach."""
    return bolt_kill_phase("phaseN6", "24,32", "down", [("left", 1), ("down", 2)])


def phase_n7():
    """Percy kill for calm, then dealer, then pedestrian kill and police, all in one accumulating launch."""
    s = Session("phaseN7", {"PP_LOAD_SLOT": "1", "PP_WARP_SHOTS": "23,36"})
    try:
        s.wait_log("PP: PP_LOAD_SLOT continued slot", 45)
        s.wait_log("PP warp: wrote", 30)
        time.sleep(2)
        s.press("down", 0.6)
        time.sleep(0.5)
        s.press("z", 1.5)
        page_dialogue(s, 12, 1.0)
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start"), 60)
        print("P: N7 percy -> %s" % line, flush=True)
        if line:
            drive_battle(s, "kill", 24, "n7percy")
        page_dialogue(s, 8, 0.9)
        s.shot("after_percy_calm")
        # dealer at (41,18): north to y19, east to x40, up, face right
        walk_tiles(s, "up", 17)
        walk_tiles(s, "right", 17)
        walk_tiles(s, "up", 1)
        s.press("right", 0.6)
        time.sleep(0.5)
        s.shot("dealer_calm")
        s.press("z", 1.5)
        s.shot("dealer_talk_calm")
        page_dialogue(s, 4, 0.9)
        # pedestrian marker at (10,9): west along y19, north to y9
        walk_tiles(s, "left", 30)
        walk_tiles(s, "up", 10)
        s.press("left", 0.6)
        s.press("down", 0.6)
        s.shot("at_ped_n7")
        line, _ = s.tail.wait(lambda l: "PP dialogue: fight_ask with" in l, 20)
        print("P: N7 ped ask -> %s" % line, flush=True)
        if line:
            page_dialogue(s, 2, 1.0)
            s.press("z", 1.5)
            page_dialogue(s, 2, 0.9)
            s.tail.wait(lambda l: l.startswith("PP: battle start"), 30)
            drive_battle(s, "kill", 20, "n7ped")
        s.shot("after_ped_n7")
        for _ in range(6):
            s.press("right", 0.4)
            s.press("down", 0.4)
            s.press("left", 0.4)
            s.press("up", 0.4)
            line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start police_"), 5)
            print("P: N7 police check -> %s" % line, flush=True)
            if line:
                break
        s.wait_log("PP: police spawn heat ", 20)
        s.shot("police_n7")
        line, _ = s.tail.wait(lambda l: l.startswith("PP: battle start police_"), 60)
        print("P: N7 police battle -> %s" % line, flush=True)
        if line:
            s.shot("police_intro_n7")
            drive_battle(s, "spare", 16, "n7police")
        page_dialogue(s, 6, 0.9)
        return s.finish()
    finally:
        restore_saves()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="ALL")
    args = ap.parse_args()
    results = {}
    if args.phase in ("A", "ALL"):
        results["A"] = phase_a()
    if args.phase in ("B", "ALL"):
        results["B"] = phase_b()
    if args.phase in ("C", "ALL"):
        results["C"] = phase_c()
    if args.phase in ("D", "ALL"):
        results["D"] = phase_d()
    if args.phase in ("E", "ALL"):
        results["E"] = phase_e()
    if args.phase in ("F", "ALL"):
        results["F"] = phase_f()
    if args.phase in ("G", "ALL"):
        results["G"] = phase_g()
    if args.phase in ("H", "ALL"):
        results["H"] = phase_h()
    if args.phase in ("I", "ALL"):
        results["I"] = phase_i()
    if args.phase in ("J", "ALL"):
        results["J"] = phase_j()
    if args.phase in ("K", "ALL"):
        results["K"] = phase_k()
    if args.phase in ("L", "ALL"):
        results["L"] = phase_l()
    if args.phase in ("M", "ALL"):
        results["M"] = phase_m()
    if args.phase == "N1":
        restore_saves()
        results["N1"] = phase_n1()
    if args.phase == "N2":
        results["N2"] = phase_n2()
    if args.phase == "N3":
        results["N3"] = phase_n3()
    if args.phase == "N4":
        results["N4"] = phase_n4()
    if args.phase == "N5":
        results["N5"] = phase_n5()
    if args.phase == "N6":
        results["N6"] = phase_n6()
    if args.phase == "N7":
        results["N7"] = phase_n7()
    print("P: sha256_slots_after " + str(sha256_slots()), flush=True)
    print("P: sha256_backup " + str({n: hashlib.sha256(open(os.path.join(BACKUP, "pp_save_0%d.json" % n), "rb").read()).hexdigest()[:12] for n in (1, 2, 3) if os.path.isfile(os.path.join(BACKUP, "pp_save_0%d.json" % n))}), flush=True)
    print("P: done " + str({k: {n: c for n, c in v.items() if c} for k, v in results.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
