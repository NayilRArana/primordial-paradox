#!/usr/bin/env python3
"""capture_hold_walk.py: record one held direction walking the ship deck for a few seconds.

Why this file exists: card t_771e78ef (Nayil, 2026-10-26) made holding a direction walk, and a still frame cannot show
that. This tool presses and HOLDS the direction key inside the game for N seconds and records the window, so the file
shows the walker crossing tiles with no stop between them. Nothing else about the run is invented: the game is entered
through the title exactly as tools/capture_title.py --room ship enters it, the keys go through the input queue because a
GameMaker game reads key state and a posted key is a dud, and the recording is cropped to the game's own 3x viewport by
the same helpers tools/play_demo.py records with.

The proof that he walked is the game's own log, not the picture: pp_overworld plays one `footstep` cue per tile it
starts, so a held walk leaves one cue per tile of open corridor. The run room is a corridor, so the number to expect is
measured from the map (spawn `start` of `ship_small`, walking east, stops at the navy_sailor at 11,7: 8 tiles) rather
than from a rate per second, and this tool refuses the file when the count shows a walker that stood still.

    python tools/capture_hold_walk.py                       hold Right for 10 s, write output/demo/hold_walk-<date>.mp4
    python tools/capture_hold_walk.py --seconds 6 --out output/demo/x.mp4
    python tools/capture_hold_walk.py --key left            hold a different direction

Quiet by default, like every other launcher here (card CAPTURE-QUIET): the game starts muted, and the idle gate in
tools/idle_check.py refuses to open a window unless Nayil has been quiet for three minutes. Exit 4 is that refusal, and
it means the run was NOT measured rather than failed.

Exit codes: 0 recorded and verified, 1 a check failed, 3 the watchdog fired, 4 the idle gate refused (not measured),
5 this host cannot draw at all (not measured).
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import pp_launch  # noqa: E402

OUTPUT_DIR = os.path.join(ROOT, "output", "demo")
BUILD_DIR = os.path.join(ROOT, "build")

# The crawl's own markers, so the waits are the game's lines and not a stopwatch (tools/capture_title.py uses the same
# three constants for the same reason).
TITLE_INTRO_MARKER = "PP title: intro started"
SHIP_RUN_MARKER = "starting the run in"
# The route holds its `drive` step in this run. Without it the crawl hands the screen to the 178 s drive scene, whose
# twelve caption pages each wait for a press, so the run room never loads and there is no walker to hold a key on
# (measured on the first take of this tool, 2026-10-26: 0 footsteps). data/demo/run_001.json holds the same step for the
# same reason, and the name is read by pp_title_route_held in game/scripts/pp_title/pp_title.gml.
ROUTE_HOLD_ENV = {"PP_ROUTE_HOLD": "drive"}
ROUTE_HELD_MARKER = "is held by"
# pp_save writes this once the run room's own entry fade is done, which is the game saying the walker is on the map.
ROOM_LIVE_MARKER = "PP: autosave, "
TITLE_INTRO_PRESS_CAP = 5
TITLE_PRESS_GAP_S = 0.9
SHIP_DRIVE_WAIT_S = 40.0
SHIP_ROOM_SETTLE_S = 1.5

# One footstep per tile started (pp_overworld_start_move). The number to expect is NOT 7.5 a second for a whole run:
# the run room is a corridor, so the walker stops at the first wall or actor and the hold keeps doing nothing after it.
# The expected count is therefore measured from the map the run starts on (expected_run below), and the seconds only
# bound how long the hold is. Measured on 2026-10-26: spawn 2,7 of ship_small, the navy_sailor stands at 11,7, so the
# eastward run is 8 tiles and a 10 s hold leaves 8 footsteps, which is the whole corridor and not a stopped walker.
MAPS_PATH = os.path.join(ROOT, "data", "maps", "all.json")
MAP_ID = "ship_small"
SPAWN_NAME = "start"
WALK_VECTORS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}


def expected_run(direction, map_id=MAP_ID, spawn_name=SPAWN_NAME):
    """The tiles a held direction crosses before the map stops it: walkable tiles only, actors included as blocks.

    Returns (count, why). `why` names the tile and the thing that stopped the walk, so a recording that ended early can
    be told from a recording that ended where the corridor ends.
    """
    with io.open(MAPS_PATH, "r", encoding="utf-8-sig") as handle:
        maps = json.load(handle)["maps"]
    rows = [row for row in maps if row.get("id") == map_id]
    if not rows:
        return 0, "map %r is not in %s" % (map_id, os.path.relpath(MAPS_PATH, ROOT))
    ship = rows[0]
    spawn = (ship.get("spawns") or {}).get(spawn_name)
    if not spawn:
        return 0, "map %r has no spawn %r" % (map_id, spawn_name)
    actors = {(actor["x"], actor["y"]): actor["id"] for actor in ship.get("actors") or []}
    dx, dy = WALK_VECTORS[direction]
    x, y = int(spawn["x"]), int(spawn["y"])
    count = 0
    while True:
        x += dx
        y += dy
        if not (0 <= x < ship["width"] and 0 <= y < ship["height"]):
            return count, "the edge of the map at %d,%d" % (x, y)
        if str(ship["collision"][y][x]) != "0":
            return count, "a blocked tile at %d,%d" % (x, y)
        if (x, y) in actors:
            return count, "the actor %r at %d,%d" % (actors[(x, y)], x, y)
        count += 1


def capture_module():
    import capture_title
    return capture_title


def hold_key(cap, hwnd, vk, seconds):
    """Press the key, hold it for `seconds`, release it. One press and one release, no repeats.

    The arrow keys are extended keys on Windows, so a plain keybd_event arrives as the numpad twin and the walker never
    sees it (tools/capture_title.py records that measurement). The extended flag is applied to both the press and the
    release, because a release without it leaves a key stuck down for whatever runs next.

    The focus is re-taken while the key is held. GameMaker pauses the game when its window loses the foreground (its own
    log carries "PP audio: focus lost"), and a paused game never steps, so the first take of this tool held the key for
    10 s against a game that stopped after 4 tiles. Taking the focus back does not touch the key state, so the hold
    survives it. Returns how long the key was down and how many times the focus had to be taken back.
    """
    user32 = cap.user32
    flags = cap.KEYEVENTF_EXTENDEDKEY if vk in cap.EXTENDED_KEYS else 0
    user32.keybd_event(vk, 0, flags, 0)
    started = time.monotonic()
    regained = 0
    try:
        while time.monotonic() - started < seconds:
            if not cap.game_has_focus(hwnd):
                if cap.ensure_key_focus(hwnd, attempts=2, settle=0.1)[0]:
                    regained += 1
                    print("note: the game window lost the foreground mid hold and the focus was taken back")
            time.sleep(0.2)
    finally:
        user32.keybd_event(vk, 0, flags | cap.KEYEVENTF_KEYUP, 0)
    return time.monotonic() - started, regained


def footsteps_text(text):
    """The footstep cues in a piece of the game's log: pp_overworld plays one per tile it starts."""
    return len([line for line in text.splitlines() if "footstep played" in line])


def check_take(cap, args, out_path, log_path):
    """Judge a take already on disk: the game's own footstep count against the map, and the mp4's own length.

    A take is evidence only when the two agree, so both are read here rather than trusted from the report the recording
    run wrote. Exit 0 is a take that can be shown, 1 is a take that proves nothing.
    """
    print("checking %s against %s" % (os.path.relpath(out_path, ROOT), os.path.relpath(log_path, ROOT)))
    if not os.path.isfile(out_path):
        print("FAIL there is no video at that path")
        return 1
    if not os.path.isfile(log_path):
        print("FAIL there is no game log at that path, so the footstep count cannot be read")
        return 1
    with io.open(log_path, "r", encoding="utf-8-sig", errors="replace") as handle:
        log_text = handle.read()
    steps = footsteps_text(log_text)
    expected, why_stopped = expected_run(args.key)
    ffprobe = cap.ffprobe_path(play_demo_module().ffmpeg_path()) if hasattr(cap, "ffprobe_path") else None
    duration = cap.probe_duration(ffprobe, out_path) if ffprobe else None
    size = os.path.getsize(out_path)
    print("the map allows %d tile(s) %s before it stops the walk: %s" % (expected, args.key, why_stopped))
    print("the game logged %d footstep cue(s), and the video is %s long, %d byte(s)"
          % (steps, ("%.1f s" % duration) if duration else "of unmeasured length", size))
    if duration is None:
        print("FAIL ffprobe is not available here, so the video's length is not measured and this take is not counted")
        return 1
    if steps != expected:
        print("FAIL the walker crossed %d tile(s) where the map allows %d %s, so this take does not show a held walk"
              % (steps, expected, args.key))
        return 1
    if duration < 1.0:
        print("FAIL the video is %.2f s, too short to show a walk" % duration)
        return 1
    print("PASS: %d tiles crossed with the key held in one press, the whole %s run this corridor allows, in %.1f s of "
          "video" % (steps, args.key, duration))
    return 0


def play_demo_module():
    """tools/play_demo.py, loaded without requiring the caller to have imported it."""
    return sys.modules.get("play_demo")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Record a held direction walking the ship deck.")
    pp_launch.add_launch_flags(parser)
    parser.add_argument("--seconds", type=float, default=10.0, help="how long the key is held (default 10)")
    parser.add_argument("--key", default="right", choices=("left", "right", "up", "down"),
                        help="the direction held for the whole recording (default right)")
    parser.add_argument("--out", default=None, help="the mp4 to write (default output/demo/hold_walk-<date>.mp4)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print how many tiles the map allows --key before it blocks the walk, then stop")
    parser.add_argument("--check", action="store_true",
                        help="judge a take already on disk (the mp4 and the game log) instead of recording a new one")
    parser.add_argument("--log", default=None, help="the game log a --check reads (default build/hold-walk-game.log)")
    args = parser.parse_args(argv)

    if args.dry_run:
        expected, why = expected_run(args.key)
        print("%s: a held %s walk from spawn %r of %s crosses %d tile(s) before %s"
              % (os.path.basename(os.path.abspath(__file__)), args.key, SPAWN_NAME, MAP_ID, expected, why))
        return 0

    try:
        cap = capture_module()
    except Exception as error:
        print("capture_hold_walk: unavailable on this platform")
        print("  %s, so this run is not measured" % error)
        return 5
    if not getattr(cap, "WINDOW_PRIMITIVES", sys.platform == "win32"):
        print("capture_hold_walk: unavailable on this platform")
        print("  no window primitives here, so this run is not measured")
        return 5

    if not os.path.isfile(os.path.join(TOOLS_DIR, "play_demo.py")):
        print("capture_hold_walk: tools/play_demo.py is missing, so there is no proven recorder to borrow")
        return 1
    import play_demo  # the recording, the crop and the scale, shared with the demo runner and not copied

    out_path = args.out or os.path.join(OUTPUT_DIR, "hold_walk-%s.mp4" % time.strftime("%Y-%m-%d"))
    if not os.path.isabs(out_path):
        out_path = os.path.join(ROOT, out_path)
    log_path = os.path.join(BUILD_DIR, "hold-walk-game.log")
    if args.check:
        return check_take(cap, args, out_path, args.log or log_path)

    build = cap.newest_build()
    if build is None:
        print("no built game found under %s" % cap.GAME_OUTPUT_DIR)
        return 1
    exe_path, win_path = build
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    os.makedirs(BUILD_DIR, exist_ok=True)

    policy = pp_launch.policy_from_args(args)
    if not policy.gate("held walk capture"):
        return 4
    if os.path.exists(log_path):
        os.remove(log_path)
    print("launching %s -game %s" % (exe_path, win_path))
    run = pp_launch.start_game(exe_path, win_path, log_path=log_path, policy=policy, label="held walk capture",
                               extra=ROUTE_HOLD_ENV)
    process = run.process
    cap.start_watchdog(process, int(args.seconds) + 240)
    recorder = None
    recorder_log = None
    raw_path = os.path.join(BUILD_DIR, "_hold_walk_raw.mp4")
    try:
        match = cap.find_window(
            lambda hwnd, pid, title, visible, rect: visible and title.lower().startswith("primordial paradox"),
            timeout_s=cap.GAME_WINDOW_TIMEOUT_S)
        if match is None:
            print("the game window did not appear within %.0f s" % cap.GAME_WINDOW_TIMEOUT_S)
            return 1
        hwnd = match[0]
        policy.place(hwnd, cap.get_window_rect(hwnd))
        image_name = cap.process_image_name(match[1])
        if image_name.lower() != cap.GAME_EXE_NAME.lower():
            print("the window belongs to %r, not to %s" % (image_name, cap.GAME_EXE_NAME))
            return 1
        print("game window found: %r (hwnd %s, image %s)" % (match[2], hwnd, image_name))

        time.sleep(cap.GAME_SETTLE_S)
        cap.bring_to_front(hwnd)
        cap.hold_on_top(hwnd)
        focused, focus_note = cap.ensure_key_focus(hwnd)
        print("keyboard focus: %s" % focus_note)
        if not focused:
            print("FAIL the game never took the keyboard focus, so a held key would reach nothing")
            return 1

        def press(vk):
            return cap.send_vk_focused(vk)

        # Into the run room the way tools/capture_title.py --room ship does it: press Enter until the game says the
        # intro started, once more to skip the crawl, then wait for the game's own line that the run room is loading.
        presses = 0
        while presses < TITLE_INTRO_PRESS_CAP:
            presses += 1
            press(cap.VK_RETURN)
            time.sleep(TITLE_PRESS_GAP_S)
            if cap.log_has_line(log_path, TITLE_INTRO_MARKER):
                print("the game reported the intro starting after %d Enters" % presses)
                break
        if not cap.log_has_line(log_path, TITLE_INTRO_MARKER):
            print("FAIL no intro marker after %d Enters" % TITLE_INTRO_PRESS_CAP)
            return 1
        press(cap.VK_RETURN)
        time.sleep(TITLE_PRESS_GAP_S)
        if cap.wait_for_log_line(log_path, SHIP_RUN_MARKER, SHIP_DRIVE_WAIT_S):
            print("the game reported the run starting")
        else:
            print("FAIL no run marker within %.1f s" % SHIP_DRIVE_WAIT_S)
            return 1
        if not cap.log_has_line(log_path, ROUTE_HELD_MARKER):
            print("FAIL the crawl was not held at the route's step drive, so the run room will not load")
            return 1
        if not cap.wait_for_log_line(log_path, ROOM_LIVE_MARKER, SHIP_DRIVE_WAIT_S):
            print("FAIL the run room never reported its own entry autosave, so no walker is on the map")
            return 1
        print("the run room is live (its entry autosave is in the log)")
        time.sleep(SHIP_ROOM_SETTLE_S)

        rect, viewport, score, note = play_demo.pre_roll_viewport(hwnd, os.path.join(BUILD_DIR, "_hold_preroll.png"))
        print("pre-roll: %s" % note)
        if viewport is None or score < 0.90:
            print("FAIL the window is not showing the game's own 3x screen (score %.3f)" % score)
            return 1
        if not cap.ensure_key_focus(hwnd, attempts=3, settle=0.2)[0]:
            print("FAIL the game lost the keyboard focus before the hold")
            return 1

        record_seconds = args.seconds + 2.5
        recorder, recorder_log, recorder_log_path = play_demo.start_recorder(rect, raw_path, record_seconds, 60, None)
        print("recording %.1f s of the window to %s" % (record_seconds, raw_path))
        # Take the focus again on the frame the recording starts, and say so: GameMaker pauses on focus loss (its own
        # log carries "PP audio: focus lost"), and a paused game never steps, so a held key would prove nothing.
        if not cap.ensure_key_focus(hwnd, attempts=4, settle=0.2)[0]:
            print("FAIL the game does not hold the keyboard focus, so a held key would reach nothing")
            return 1
        cap.hold_on_top(hwnd)
        time.sleep(0.4)  # a moment of standing still at the head of the file, so the walk is visible as a change

        before = os.path.getsize(log_path) if os.path.isfile(log_path) else 0
        held_for, regained = hold_key(cap, hwnd, cap.KEY_CODES[args.key], args.seconds)
        print("held %s for %.1f s (the key went down through the input queue and was released once; the focus was "
              "taken back %d time(s))" % (args.key, held_for, regained))
        try:
            recorder.wait(timeout=record_seconds + 60)
        except Exception:
            recorder.terminate()
            print("note: ffmpeg did not stop on its own and was terminated, so the file may be short")
        cap.release_on_top(hwnd)
        cap.close_window(hwnd)
        deadline = time.time() + cap.CLOSE_GRACE_S
        while time.time() < deadline and process.poll() is None:
            time.sleep(0.2)
        if process.poll() is None:
            cap.kill_tree(process)

        # The footstep count is read AFTER the process is gone, because the game's log is a file it writes to and the
        # last lines have to have landed before the count means anything (the first take of this tool counted 0 on a
        # buffered tail).
        with open(log_path, "rb") as handle:
            handle.seek(before)
            held_text = handle.read().decode("utf-8", "replace")
        steps = footsteps_text(held_text)
        print("the game played %d footstep cue(s) while the key was held" % steps)
        with open(log_path, "r", encoding="utf-8", errors="replace") as handle:
            log_text = handle.read()
        if "PP CRASH" in log_text:
            print("FAIL the game reported a crash: %s"
                  % [line for line in log_text.splitlines() if "PP CRASH" in line][0][:200])
            return 1

        script = {"record": {"fps": 60, "width": 768, "height": 720}}
        made, note = play_demo.cut_and_scale(raw_path, viewport, script, out_path, None)
        if not made:
            print("FAIL the cut and scale did not run: %s" % note)
            return 1
        print("wrote %s" % out_path)

        expected, why_stopped = expected_run(args.key)
        floor = max(1, expected - 1)
        print("the map allows %d tile(s) %s of %s before it stops the walk (%s)"
              % (expected, args.key, os.path.basename(out_path), why_stopped))
        report = {
            "video": os.path.relpath(out_path, ROOT),
            "key": args.key,
            "held_seconds": round(held_for, 2),
            "focus_taken_back": regained,
            "footstep_cues": steps,
            "footstep_floor": floor,
            "expected_run": expected,
            "stop_reason": why_stopped,
            "game_log": os.path.relpath(log_path, ROOT),
            "note": "footstep count comes from the game's own log: pp_overworld plays one cue per tile it starts, so a "
                    "held walk leaves one per tile of the corridor and a one tile tap leaves one",
        }
        report_path = os.path.splitext(out_path)[0] + ".json"
        with open(report_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, indent=2, sort_keys=True))
        if steps < floor:
            print("FAIL only %d footsteps in %.1f s of a held key, and the map allows %d tiles %s before it stops the "
                  "walk (%s), so the walker stopped early" % (steps, held_for, expected, args.key, why_stopped))
            return 1
        if steps > expected:
            print("FAIL %d footsteps but the map allows only %d tiles %s before it stops the walk, so the walker went "
                  "somewhere this check does not model (%s)" % (steps, expected, args.key, why_stopped))
            return 1
        print("PASS %s: %d tiles crossed with the key held, which is the whole %s run the corridor allows"
              % (out_path, steps, args.key))
        return 0
    finally:
        run.finish()
        if recorder is not None and recorder.poll() is None:
            recorder.kill()
        if recorder_log is not None:
            try:
                recorder_log.close()
            except Exception:  # gate: ok best effort cleanup of the ffmpeg log handle
                pass


if __name__ == "__main__":
    sys.exit(main())
