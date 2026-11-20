#!/usr/bin/env python3
"""capture_intro.py: record the opening from a cold boot to control, and cut a still at each beat.

Card PP-CUTSCENE-REAL (t_83c3840b). The card asks for evidence of four beats: B1 the car park, B3 the old man at
the door, B6 the quay in the hurricane, B7 the merge. A still is what a reviewer can look at; the recording is what
shows the beats are in order and that the intro plays with no key after NEW GAME.

What it does, in one run:

  1. removes the title's opening marker, so the title is in its first boot phase and the keys below start from a
     known state,
  2. launches the built game (through tools/pp_launch.py, so the idle gate and the quiet launch are the same ones
     every other capture uses) and waits for its window,
  3. presses confirm twice, 0.7 s apart: PRESS START, then NEW GAME. Nothing after that. The intro's own holds
     carry it from there, which is the card's no input requirement being measured rather than claimed,
  4. copies that window's own contents once every tenth of a second, into build/intro-frames/,
  5. watches the game's log for the beats and notes which frame each one landed on,
  6. joins the copied frames into an mp4 and moves the beat frames out as stills.

Why the window's contents and not the screen: this machine has an always on top desktop overlay, and screen
captures of this card recorded it instead of the game (3095 colours of dashboard, while the game's own log said the
intro had played underneath). A copy of the window itself does not care what is lying over it.

It writes, under output/intro/:

    intro-<date>.mp4          the recording
    intro-<date>_b1.png       the car park, the engine gone, the two of them by the bays
    intro-<date>_b3.png       back outside, Urien calling from the door
    intro-<date>_b4.png       the drive out
    intro-<date>_b6.png       the quay, the storm, the water
    intro-<date>_b7.png       the merge
    intro-<date>_b8.png       control, on the quay
    intro-<date>.json         every beat's frame and time, and the log line that proved it

Usage:
    python tools/capture_intro.py                 record and cut the stills
    python tools/capture_intro.py --seconds 150   give it longer
    python tools/capture_intro.py --keep-open     leave the game running when the recording stops
"""

from __future__ import annotations

import argparse
import ctypes
import datetime
import io
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import capture_title as ct  # noqa: E402  the window, the key press, the idle policy and the build lookup
import pp_launch  # noqa: E402

CARD = "PP-CUTSCENE-REAL (t_83c3840b)"
OUT_DIR = os.path.join(ROOT, "output", "intro")
BUILD_DIR = os.path.join(ROOT, "build")
FRAME_DIR = os.path.join(BUILD_DIR, "intro-frames")
FPS = 8
SHOWN_FPS = 30

# Each beat is the log line the game writes when the beat happens, and how far after it to take the still. The
# offset is measured from the line's own arrival, so a slower machine moves the still with the beat. `nth` picks a
# repeated line: the car park cuts to black twice, and B2 is the first cut while B5 is the second.
BEATS = [
    {"id": "b1", "needle": "PP audio: ambience park_ambient loop started", "after": 1.2,
     "why": "B1 the car park: the engine off, the breeze, the two of them by the bays"},
    {"id": "b2", "needle": "PP scene: cut out at s0_carpark", "after": 1.0,
     "why": "B2 the cut to black, held"},
    {"id": "b3", "needle": "PP say: c_urien_call", "after": 1.2,
     "why": "B3 back outside: Urien calls from the door, Zander answers him"},
    {"id": "b4", "needle": "PP audio: ambience car_engine_loop loop started", "after": 1.5,
     "why": "B4 the drive out: the car again, the lane, the rain"},
    {"id": "b5", "needle": "PP scene: cut out at s0_carpark", "nth": 2, "after": 0.45,
     "why": "B5 the second cut to black, held"},
    {"id": "b6", "needle": "PP audio: ambience water_quay loop started", "after": 2.0,
     "why": "B6 the quay: the hurricane, the water, the two of them on the arrival street"},
    {"id": "b7", "needle": "PP audio: merge_swell played", "after": -0.6,
     "why": "B7 the merge: Konrad's sprite one tile from Zander's, the frame before they overlap"},
    {"id": "b8", "needle": "PP scene: s0_quay end", "after": 1.0,
     "why": "B8 control: the merge done, the player on the quay"},
]

TITLE_KEYS = [("enter", 2.6), ("enter", 3.4)]   # PRESS START, then NEW GAME


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]


def grab_window(hwnd):
    """One frame of the window's own contents as a PIL image, or None when the copy failed.

    PrintWindow with PW_RENDERFULLCONTENT is the call that asks a Direct3D window to draw itself into someone
    else's bitmap. Without that flag the copy comes back black on this runtime.
    """
    from PIL import Image

    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    rect = ct.get_window_rect(hwnd)
    if rect is None:
        return None
    _left, _top, width, height = rect
    if width <= 0 or height <= 0:
        return None
    window_dc = user32.GetWindowDC(hwnd)
    if not window_dc:
        return None
    mem_dc = gdi32.CreateCompatibleDC(window_dc)
    bitmap = gdi32.CreateCompatibleBitmap(window_dc, width, height)
    gdi32.SelectObject(mem_dc, bitmap)
    try:
        if not user32.PrintWindow(hwnd, mem_dc, 0x00000002):
            return None
        info = BITMAPINFO()
        info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        info.bmiHeader.biWidth = width
        info.bmiHeader.biHeight = -height          # negative: top down, so the image is not upside down
        info.bmiHeader.biPlanes = 1
        info.bmiHeader.biBitCount = 32
        info.bmiHeader.biCompression = 0           # BI_RGB
        buffer = ctypes.create_string_buffer(width * height * 4)
        if not gdi32.GetDIBits(mem_dc, bitmap, 0, height, buffer, ctypes.byref(info), 0):
            return None
        return Image.frombuffer("RGB", (width, height), buffer, "raw", "BGRX", 0, 1).copy()
    finally:
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(hwnd, window_dc)


def read_new(path, offset):
    """Every complete line written to path after byte offset, and the offset after them."""
    if not os.path.isfile(path):
        return [], offset
    with open(path, "rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        if size < offset:
            offset = 0
        handle.seek(offset)
        raw = handle.read()
        offset += len(raw)
    text = raw.decode("utf-8", "replace")
    lines = text.splitlines()
    if text and not text.endswith("\n") and lines:
        # A part written line is not a line yet: step back to its start so the next read sees it whole.
        offset -= len(lines[-1])
        lines = lines[:-1]
    return [line.rstrip("\r") for line in lines], offset


def main():
    parser = argparse.ArgumentParser(description="record the opening and cut a still per beat")
    parser.add_argument("--seconds", type=float, default=140.0, help="longest recording, in seconds")
    parser.add_argument("--keep-open", action="store_true", help="leave the game running after the recording")
    args = parser.parse_args()

    policy = pp_launch.Policy()
    if not policy.gate("intro capture"):
        print("the idle gate refused the launch; nothing was recorded")
        return pp_launch.EXIT_REFUSED

    build = ct.newest_build()
    if build is None:
        print("no built game found under %s" % ct.GAME_OUTPUT_DIR)
        return 1
    exe_path, win_path = build
    ffmpeg = ct.find_ffmpeg()
    if not ffmpeg:
        print("ffmpeg is not on this machine, so the frames cannot be joined into a recording")
        return 1

    # A cold boot: the title's first boot phase is what a new player sees, and it is the phase the two presses
    # below are written against.
    if os.path.isfile(ct.KEYS_SEEN_FILE):
        os.remove(ct.KEYS_SEEN_FILE)
        print("removed the opening marker, so the title starts in its first boot phase")

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(BUILD_DIR, exist_ok=True)
    if os.path.isdir(FRAME_DIR):
        shutil.rmtree(FRAME_DIR, ignore_errors=True)
    os.makedirs(FRAME_DIR, exist_ok=True)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    video = os.path.join(OUT_DIR, "intro-%s.mp4" % stamp)
    game_log = os.path.join(BUILD_DIR, "intro-game.log")
    if os.path.isfile(game_log):
        os.remove(game_log)

    log_handle = open(game_log, "wb")
    print("launching %s -game %s" % (exe_path, win_path))
    run = pp_launch.start_game(exe_path, win_path, log=log_handle, log_path=game_log, policy=policy,
                               label="intro capture")
    process = run.process
    frames = []
    stop = threading.Event()

    def grab_loop(window_handle):
        index = 0
        next_at = time.time()
        while not stop.is_set() and index < 6000:
            started = time.time()
            image = grab_window(window_handle)
            if image is not None:
                path = os.path.join(FRAME_DIR, "%05d.png" % index)
                image.save(path)
                frames.append((index, started, path))
                index += 1
            next_at += 1.0 / FPS
            delay = next_at - time.time()
            if delay > 0:
                time.sleep(delay)
            else:
                next_at = time.time()

    rect = None
    pressed = []
    beats = {}
    transcript = []
    seen_counts = {}
    try:
        window = ct.find_window(lambda hwnd, pid, title, visible, rect: pid == process.pid, 25.0)
        if window is None:
            print("the game opened no window, so there is nothing to record")
            return 1
        hwnd = window[0]
        rect = ct.get_window_rect(hwnd)
        if rect is None:
            print("the game's window has no rectangle, so there is nothing to record")
            return 1
        print("window %s at %r" % (window[2] or "(no title)", rect))
        ct.ensure_key_focus(hwnd)

        grabber = threading.Thread(target=grab_loop, args=(hwnd,), daemon=True)
        grabber.start()
        t_rec = time.time()
        print("copying frames to %s at %d fps for at most %.0f s" % (FRAME_DIR, FPS, args.seconds))

        offset = 0
        while True:
            elapsed = time.time() - t_rec
            for name, at in TITLE_KEYS:
                if any(p[0] == name and p[1] == at for p in pressed):
                    continue
                if elapsed >= at:
                    ok = ct.send_vk(hwnd, ct.KEY_CODES[name])
                    pressed.append((name, at, ok))
                    print("key %s at %.1f s: %s" % (name, elapsed, ok))
            lines, offset = read_new(game_log, offset)
            for line in lines:
                # The game's own log has no clock. The capture has one, so every line is stamped on the way past and
                # the transcript written at the end is what "each beat with a timestamp" means here.
                transcript.append((round(elapsed, 2), line))
                # Count each needle once per line, not once per beat: two beats can watch the same line (the first
                # cut and the second), and a per beat counter would let the second fire on the first cut's line.
                for needle in {beat["needle"] for beat in BEATS if beat["needle"] in line}:
                    seen_counts[needle] = seen_counts.get(needle, 0) + 1
                for beat in BEATS:
                    if beat["id"] in beats:
                        continue
                    if beat["needle"] not in line:
                        continue
                    if seen_counts.get(beat["needle"], 0) != beat.get("nth", 1):
                        continue
                    beats[beat["id"]] = {"at": round(elapsed, 2), "line": line, "after": beat["after"]}
                    print("beat %s at %.1f s: %s" % (beat["id"], elapsed, line))
            if elapsed >= args.seconds:
                break
            if all(beat["id"] in beats for beat in BEATS) and elapsed > max(b["at"] for b in beats.values()) + 2.5:
                break
            time.sleep(0.1)
        stop.set()
        grabber.join(timeout=20)
    finally:
        if not args.keep_open:
            try:
                process.terminate()
            except OSError as error:
                # A run that reached its own end has already closed, so there is nothing left to stop.
                print("the game was already gone when the capture stopped: %r" % (error,))
        run.finish()
        log_handle.close()

    if not frames:
        print("not one frame was copied from the window, so there is no recording")
        return 1

    span = frames[-1][1] - frames[0][1]
    print("copied %d frames over %.1f s" % (len(frames), span))
    join = subprocess.run([ffmpeg, "-hide_banner", "-y", "-framerate", str(FPS),
                           "-i", os.path.join(FRAME_DIR, "%05d.png"),
                           # yuv420p wants even sides and a window rect can be odd by a pixel, which is what
                           # failed the first join of this card with "Generic error in an external library".
                           "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                           "-r", str(SHOWN_FPS), "-c:v", "libx264", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", video],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if join.returncode != 0 or not os.path.isfile(video):
        tail = join.stdout.decode("utf-8", "replace").splitlines()[-8:]
        print("ffmpeg could not join the frames:\n%s" % "\n".join(tail))
        return 1

    t_zero = frames[0][1]
    receipt = {"card": CARD, "when": stamp, "video": video, "window": rect, "frames": len(frames),
               "seconds": round(span, 1), "fps": FPS,
               "keys": [{"key": k, "at": round(at, 2), "sent": ok} for k, at, ok in pressed],
               "beats": {}, "stills": {}}
    stills_ok = True
    for beat in BEATS:
        got = beats.get(beat["id"])
        if not got:
            continue
        wanted = t_zero + got["at"] + beat["after"]
        nearest = min(frames, key=lambda item: abs(item[1] - wanted))
        path = os.path.join(OUT_DIR, "intro-%s_%s.png" % (stamp, beat["id"]))
        # A copy, never a move: two beats can name the same frame (the cut and the beat after it sit close), and a
        # move takes the file the second still needs.
        shutil.copyfile(nearest[2], path)
        at = nearest[1] - t_zero
        receipt["stills"][beat["id"]] = {"path": path, "frame": nearest[0], "at": round(at, 2), "why": beat["why"]}
        got["frame"] = nearest[0]
        print("still %s from frame %d at %.2f s: %s" % (beat["id"], nearest[0], at, path))
        if not (os.path.isfile(path) and os.path.getsize(path) > 1000):
            stills_ok = False
            print("still %s is empty" % beat["id"])
    receipt["beats"] = beats

    transcript_path = os.path.join(OUT_DIR, "intro-%s.log" % stamp)
    with io.open(transcript_path, "w", encoding="utf-8") as handle:
        handle.write("# the game's run log, stamped by tools/capture_intro.py at the moment each line arrived\n")
        handle.write("# card %s, recording %s, seconds are from the first copied frame\n" % (CARD, stamp))
        handle.write("# beats: %s\n" % ", ".join("%s=%.2fs" % (k, v["at"]) for k, v in sorted(beats.items())))
        for at, line in transcript:
            handle.write("%8.2f  %s\n" % (at, line))
    receipt["transcript"] = transcript_path
    print("transcript %s (%d lines)" % (transcript_path, len(transcript)))

    receipt_path = os.path.join(OUT_DIR, "intro-%s.json" % stamp)
    with io.open(receipt_path, "w", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2, ensure_ascii=False)
        handle.write("\n")

    missing = [beat["id"] for beat in BEATS if beat["id"] not in beats]
    print("")
    print("recorded %s (%.1f MB, %d frames)" % (video, os.path.getsize(video) / (1024.0 * 1024.0), len(frames)))
    for beat in BEATS:
        got = beats.get(beat["id"])
        print("  %s %s" % (beat["id"], ("%.1f s  %s" % (got["at"], beat["why"])) if got else "MISSING"))
    print("receipt %s" % receipt_path)
    if missing:
        print("these beats were not seen in the log: %s" % ", ".join(missing))
        return 1
    return 0 if stills_ok else 1


if __name__ == "__main__":
    sys.exit(main())
