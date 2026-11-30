#!/usr/bin/env python3
"""check_title_cold_boot.py: measure the S1 cold boot claim on a take (or on one frame).

Why this file exists
    Judge panel fix 4 (card t_c0bd0757): the demo's S1 caption says "Cold boot to menu takes 14 seconds.
    CONTINUE is dim, because nothing is saved yet." Every take on disk before this tool was recorded with a
    save present, so the menu drew CONTINUE in the plain ink and the second half of that caption was false
    (measured 2026-11-13: 0 pixels of the disabled rule in every menu frame of demo-talk-2026-10-26.mp4 and
    of demo_2026-11-04/raw_title.mkv). A caption is not evidence; this is the measurement behind it.

What it measures, all of it from the picture and the game's own log
    1. the menu window is up at the second asked for (its top border is a white line at native y=148..149,
       PP_TITLE_MENU_WIN_Y, x=56..200, PP_TITLE_MENU_WIN_X .. +W), and
    2. the CONTINUE row (native y=156+12 .. +8) carries the disabled rule PP_TITLE_DIM draws
       (game/scripts/pp_title/pp_title.gml, pp_title_draw_disabled: a 1 px line at y+4 across the text), and
    3. the row above it (NEW GAME) does not, so a green background cannot pass as the rule, and
    4. with --log, the game's own log says "PP title: first boot", which is the opening shot a cold boot
       plays and no later launch does (pp_title_enter).

    The rule is a contiguous horizontal run, not a count: the window's own border and the grass behind it
    are green in some frames, and a run of a hundred pixels inside the box is what only the rule makes.

Usage
    python tools\\check_title_cold_boot.py --video output\\demo\\run_s1_cold.mp4 --at 15.0
    python tools\\check_title_cold_boot.py --frame output\\menu_15s.png --at 15.0
    python tools\\check_title_cold_boot.py --selftest

Exit codes
    0  every measurement passed
    1  a measurement failed, or the frame could not be read
    2  the tool cannot run here (no ffmpeg for a video, or no PIL)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(os.path.abspath(__file__))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

# The frame is the game's own 256x240 screen at a whole scale. Every capture this project delivers is 3x
# (768x720), and the tool refuses anything it has no lattice for rather than guessing an offset.
NATIVE_W, NATIVE_H = 256, 240
KNOWN_SCALES = (3, 4)

# pp_title.gml's menu window, in native pixels.
WIN_X, WIN_Y = 56, 148
WIN_W = 144
ROW_Y, ROW_STEP, ROW_H = 156, 12, 8
CONTINUE_ROW = 1
NEW_GAME_ROW = 0
# pp_title_draw_disabled draws the rule at _y + 4 across the text's own width.
RULE_OFFSET = 4
# The rule has to be this many contiguous pixels long to count: the widest label is SETTINGS at 8 glyphs
# (48 px at 6 px a glyph), and a run this long inside the box cannot be background.
RULE_MIN_RUN = 40

# The white border ink and the disabled rule, in the values the game draws (pp_config.gml:
# PP_TITLE_WHITE rgb(248,248,248), PP_TITLE_DIM rgb(0,88,0)). h264 moves both, so the tests are ranges.
WHITE_MIN = 200
DIM_R = 60
DIM_G = (48, 150)
DIM_B = 60
DIM_LEAD = 25  # how far green has to stand above the other two channels


def pillow():
    try:
        from PIL import Image  # noqa: F401
        return Image
    except ImportError:
        return None


def ffmpeg_path():
    found = shutil.which("ffmpeg")
    if found:
        return found
    pattern = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    if os.path.isdir(pattern):
        for name in sorted(os.listdir(pattern)):
            if name.lower().startswith("gyan.ffmpeg"):
                candidate = os.path.join(pattern, name)
                for sub in sorted(os.listdir(candidate)):
                    exe = os.path.join(candidate, sub, "bin", "ffmpeg.exe")
                    if os.path.isfile(exe):
                        return exe
    return None


def frame_from_video(video, at, work):
    ffmpeg = ffmpeg_path()
    if not ffmpeg:
        return None
    out = os.path.join(work, "frame_%.3f.png" % at)
    result = subprocess.run([ffmpeg, "-v", "error", "-y", "-ss", "%.3f" % at, "-i", video,
                             "-frames:v", "1", out], capture_output=True, text=True)
    return out if result.returncode == 0 and os.path.isfile(out) else None


def scale_of(width, height):
    for scale in KNOWN_SCALES:
        if width == NATIVE_W * scale and height == NATIVE_H * scale:
            return scale
        if width == NATIVE_W * scale and height > NATIVE_H * scale:  # a caption band below the picture
            return scale
    return None


def is_white(pixel):
    return pixel[0] >= WHITE_MIN and pixel[1] >= WHITE_MIN and pixel[2] >= WHITE_MIN


def is_dim(pixel):
    r, g, b = pixel[0], pixel[1], pixel[2]
    return r <= DIM_R and DIM_G[0] <= g <= DIM_G[1] and b <= DIM_B and g - max(r, b) >= DIM_LEAD


def longest_run(pixels, test):
    best = run = 0
    for pixel in pixels:
        if test(pixel):
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def row_pixels(image, scale, y_native, h_native=1):
    """One native row (or band) of the menu box, as a flat list of pixels, at the frame's own scale."""
    y0 = y_native * scale
    y1 = (y_native + h_native) * scale
    x0 = WIN_X * scale
    x1 = (WIN_X + WIN_W) * scale
    crop = image.crop((x0, y0, x1, y1)).convert("RGB")
    width, _height = crop.size
    return [crop.getpixel((x, y)) for y in range(crop.size[1]) for x in range(width)], width


def measure(image):
    """Every number this tool asserts on one frame. A dict, so a caller can print or test it."""
    scale = scale_of(image.size[0], image.size[1])
    if scale is None:
        return {"error": "the frame is %dx%d and this tool only knows %s"
                         % (image.size[0], image.size[1],
                            " and ".join("%dx%d" % (NATIVE_W * s, NATIVE_H * s) for s in KNOWN_SCALES))}
    border, border_w = row_pixels(image, scale, WIN_Y, 2)
    menu_top_run = longest_run(border, is_white)
    out = {"scale": scale, "menu_border_run": menu_top_run, "menu_up": menu_top_run >= border_w // 3}

    rows = {}
    for name, index in (("NEW GAME", NEW_GAME_ROW), ("CONTINUE", CONTINUE_ROW)):
        y = ROW_Y + index * ROW_STEP
        band, width = row_pixels(image, scale, y, ROW_H)
        rows[name] = {"white": longest_run(band, is_white), "dim": longest_run(band, is_dim)}
    out["rows"] = rows
    out["continue_struck"] = rows["CONTINUE"]["dim"] >= RULE_MIN_RUN * scale
    out["new_game_plain"] = rows["NEW GAME"]["dim"] < RULE_MIN_RUN * scale
    return out


def log_says_cold_boot(path):
    """The game's own line for a first boot (pp_title_enter). None when the file cannot be read."""
    if not path or not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    return "PP title: first boot" in text


def check(frame_path, at, log_path=None, say=print):
    Image = pillow()
    if Image is None:
        say("FAIL PIL is not installed, so no frame can be read")
        return 2
    if not os.path.isfile(frame_path):
        say("FAIL no frame at %s" % frame_path)
        return 1
    image = Image.open(frame_path)
    got = measure(image)
    if "error" in got:
        say("FAIL %s" % got["error"])
        return 1
    say("frame %s at %.3f s: scale %d, menu border run %d (%s)"
        % (os.path.basename(frame_path), at, got["scale"], got["menu_border_run"],
           "menu up" if got["menu_up"] else "menu NOT up"))
    say("rows: NEW GAME white %d dim %d | CONTINUE white %d dim %d"
        % (got["rows"]["NEW GAME"]["white"], got["rows"]["NEW GAME"]["dim"],
           got["rows"]["CONTINUE"]["white"], got["rows"]["CONTINUE"]["dim"]))
    failed = []
    if not got["menu_up"]:
        failed.append("the menu window is not on screen at %.3f s" % at)
    if not got["continue_struck"]:
        failed.append("CONTINUE carries no disabled rule at %.3f s (longest dim run %d, need %d)"
                      % (at, got["rows"]["CONTINUE"]["dim"], RULE_MIN_RUN * got["scale"]))
    if not got["new_game_plain"]:
        failed.append("NEW GAME carries a dim run too, so the measurement is not specific to the row")
    if log_path is not None:
        cold = log_says_cold_boot(log_path)
        if cold is None:
            failed.append("the log %s could not be read" % log_path)
        elif not cold:
            failed.append("the log carries no 'PP title: first boot' line, so this launch was not a cold boot")
        else:
            say("log: PP title: first boot is present, so the opening shot played")
    for line in failed:
        say("FAIL %s" % line)
    return 1 if failed else 0


def draw_selftest_frames(Image, work):
    """Two frames that differ only by the rule pp_title_draw_disabled draws, plus one with no menu.

    The point of the pair is that this tool can tell them apart: a checker that passes both would pass a
    take whose CONTINUE is enabled, which is the defect the card was raised for.
    """
    scale = 3
    size = (NATIVE_W * scale, NATIVE_H * scale)
    font_x0, font_y0 = WIN_X + 34, ROW_Y
    plain = Image.new("RGB", size, (0, 0, 0))
    for x in range(WIN_X * scale, (WIN_X + WIN_W) * scale):
        for y in range(WIN_Y * scale, (WIN_Y + 2) * scale):
            plain.putpixel((x, y), (248, 248, 248))
    # four labels, as blocks of white ink 5 px tall and 6 px a glyph, at the game's own row lattice
    for index, label in enumerate(("NEW GAME", "CONTINUE", "SETTINGS", "QUIT")):
        y = (ROW_Y + index * ROW_STEP) * scale
        x = (WIN_X + 50) * scale
        for glyph in range(len(label)):
            for gx in range(5 * scale):
                for gy in range(7 * scale):
                    plain.putpixel((x + glyph * 6 * scale + gx, y + gy), (248, 248, 248))
    struck = plain.copy()
    y = (ROW_Y + CONTINUE_ROW * ROW_STEP + RULE_OFFSET) * scale
    width = len("CONTINUE") * 6 * scale
    for x in range(font_x0 * scale, font_x0 * scale + width):
        for dy in range(scale):
            struck.putpixel((x, y + dy), (0, 88, 0))
    none = Image.new("RGB", size, (20, 30, 60))
    paths = {}
    for name, frame in (("plain", plain), ("struck", struck), ("none", none)):
        path = os.path.join(work, "selftest_%s.png" % name)
        frame.save(path)
        paths[name] = path
    return paths


def selftest(say=print):
    Image = pillow()
    if Image is None:
        say("FAIL PIL is not installed")
        return 2
    work = tempfile.mkdtemp(prefix="coldboot-selftest-")
    try:
        paths = draw_selftest_frames(Image, work)
        results = {}
        for name, path in paths.items():
            results[name] = measure(Image.open(path))
        ok = True
        if not results["plain"]["menu_up"]:
            say("FAIL the plain frame's own window border was not found")
            ok = False
        if results["plain"]["continue_struck"]:
            say("FAIL a CONTINUE row with no rule was reported as struck")
            ok = False
        if not results["struck"]["continue_struck"]:
            say("FAIL a CONTINUE row with the rule was not reported as struck")
            ok = False
        if not results["struck"]["new_game_plain"]:
            say("FAIL the struck frame's NEW GAME row was reported as struck")
            ok = False
        if results["none"]["menu_up"] or results["none"]["continue_struck"]:
            say("FAIL a frame with no menu was reported as having one")
            ok = False
        say("selftest: plain struck=%s, struck struck=%s, no menu up=%s"
            % (results["plain"]["continue_struck"], results["struck"]["continue_struck"],
               results["none"]["menu_up"]))
        say("selftest PASS" if ok else "selftest FAIL")
        return 0 if ok else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Measure the S1 cold boot claim on a take or a frame.")
    parser.add_argument("--video", help="a recorded take to sample")
    parser.add_argument("--frame", help="a single PNG instead of a take")
    parser.add_argument("--at", type=float, default=15.0, help="the second to measure (default 15.0)")
    parser.add_argument("--log", help="the game log of the take, for the 'PP title: first boot' line")
    parser.add_argument("--json", action="store_true", help="one json line instead of prose")
    parser.add_argument("--selftest", action="store_true", help="prove the measurement on drawn frames")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if not args.video and not args.frame:
        parser.error("give --video, --frame or --selftest")
    work = tempfile.mkdtemp(prefix="coldboot-")
    try:
        frame_path = args.frame
        if not frame_path:
            frame_path = frame_from_video(args.video, args.at, work)
            if frame_path is None:
                print("FAIL ffmpeg was not found or wrote no frame from %s" % args.video)
                return 2
        if args.json:
            Image = pillow()
            if Image is None:
                print(json.dumps({"error": "PIL is not installed"}))
                return 2
            got = measure(Image.open(frame_path))
            got["cold_boot_line"] = log_says_cold_boot(args.log)
            print(json.dumps(got))
            return 0
        return check(frame_path, args.at, args.log)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
