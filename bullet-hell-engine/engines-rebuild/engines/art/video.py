"""Stage 5, video: the moves on a snowy night, as an animated GIF.

Input: sheet.json plus sheet.png beside it. Output: video.gif (512 by 488,
86 ms a picture, loops) and video.json (width, height, milliseconds, sky,
moves).
"""
from __future__ import annotations

import random
from pathlib import Path

import numpy as np
from PIL import Image

from . import common

LOGICAL_W = 256
LOGICAL_H = 243
SCALE = 2
PICTURE_MS = 86
GROUND_TOP = 212
GROUND_SNOW = 232
FOOT_ROW = 224
# A small 3 by 5 pixel font, so the picture keeps to a small palette.
FONT3X5 = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "011"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    "Z": ["111", "001", "010", "100", "111"],
    " ": ["000", "000", "000", "000", "000"],
}


def _pixel_text(frame, x, y, text, colour=(0, 0, 0)):
    for offset, char in enumerate(str(text).upper()):
        glyph = FONT3X5.get(char, FONT3X5[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px = x + offset * 4 + gx
                    py = y + gy
                    if 0 <= px < frame.shape[1] and 0 <= py < frame.shape[0]:
                        frame[py, px] = colour
SCRIPT = [
    ("bob", 5, 64, 112),
    ("idle", 2, 112, 112),
    ("blink", 1, 112, 112),
    ("windup", 1, 112, 112),
    ("idle", 1, 112, 112),
    ("hurt", 1, 112, 112),
    ("idle", 1, 112, 112),
    ("bob", 5, 112, 192),
]


class VideoError(Exception):
    pass


def _pick_sky(seed, sprite_palette):
    body = common.hex_rgb(sprite_palette[1])
    body_bright = common.brightness(body)
    scored = []
    for index, (name, value) in enumerate(common.SKY_CHOICES):
        sky_bright = common.brightness(common.hex_rgb(value))
        cost = 0.0
        if abs(sky_bright - body_bright) < 90:
            cost += 16.0
        if name == "black":
            cost += 1.0
        scored.append((cost, index, name, value))
    best = min(s[0] for s in scored)
    tied = [s for s in scored if s[0] == best]
    return min(tied, key=lambda s: (s[1] - seed) % len(common.SKY_CHOICES))


def run(input_path, out_dir, seed=0, size=48):
    input_path = Path(input_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not input_path.exists():
        raise VideoError("input not found: %s" % input_path)
    sheet_json = common.read_json(input_path)
    sheet_path = input_path.parent / "sheet.png"
    if not sheet_path.exists():
        raise VideoError("sheet.png must sit beside %s" % input_path)
    sheet = Image.open(sheet_path).convert("RGBA")
    frame_w = int(sheet_json["frame_w"])
    frame_h = int(sheet_json["frame_h"])
    foot = sheet_json.get("foot", [frame_w // 2, frame_h - 8])
    moves = sheet_json["moves"]
    colours = sheet_json["colours"]
    frames = [sheet.crop((i * frame_w, 0, (i + 1) * frame_w, frame_h))
              for i in range(int(sheet_json.get("frame_count", sheet.width // frame_w)))]

    sky_cost, sky_index, sky_name, sky_hex = _pick_sky(seed, colours)
    sky_rgb = common.hex_rgb(sky_hex)
    ground_rgb = common.hex_rgb("a4e4fc")
    snow_ground_rgb = common.hex_rgb("fcfcfc")
    dot_slow = common.hex_rgb("bcbcbc")
    dot_fast = common.hex_rgb("fcfcfc")

    rng = random.Random(seed)
    dots = []
    for _ in range(70):
        x = rng.randrange(LOGICAL_W)
        y = rng.randrange(LOGICAL_H)
        speed = 1 + rng.randrange(2)
        dots.append((x, y, speed))

    # Expand the script into pictures: (move name, frame index, foot x)
    pictures = []
    for move_name, times, x_from, x_to in SCRIPT:
        move = moves[move_name]
        move_frames = list(move["frames"])
        move_ms = list(move["ms"])
        if move_name == "blink":
            move_ms = [min(480, ms) if ms > 480 else ms for ms in move_ms]
        row_pictures = []
        for _ in range(int(times)):
            for frame_index, ms in zip(move_frames, move_ms):
                count = max(1, int(round(ms / float(PICTURE_MS))))
                row_pictures.extend([frame_index] * count)
        total = max(1, len(row_pictures))
        for number, frame_index in enumerate(row_pictures):
            t = number / float(max(1, total - 1)) if total > 1 else 0.0
            foot_x = int(round(x_from + (x_to - x_from) * t))
            pictures.append((move_name, frame_index, foot_x))

    base = np.zeros((LOGICAL_H, LOGICAL_W, 3), dtype=np.uint8)
    base[:, :] = sky_rgb
    base[GROUND_TOP:GROUND_SNOW, :] = ground_rgb
    base[GROUND_SNOW:, :] = snow_ground_rgb

    rgb_frames = []
    for t, (move_name, frame_index, foot_x) in enumerate(pictures):
        frame = base.copy()
        for (x, y, speed) in dots:
            row = (y + t * speed) % LOGICAL_H
            col = (x + t // 6) % LOGICAL_W  # RUNBOOK: shifts 1 column every 6 pictures
            frame[row, col] = dot_slow if speed == 1 else dot_fast
        image = Image.fromarray(frame, "RGB")
        sprite = frames[frame_index].resize((frame_w * 2, frame_h * 2), Image.NEAREST)
        # foot of the doubled frame lands on FOOT_ROW at foot_x
        px = foot_x - int(foot[0]) * 2
        py = FOOT_ROW - int(foot[1]) * 2
        image.paste(sprite, (px, py), sprite)
        arr = np.asarray(image, dtype=np.uint8).copy()
        _pixel_text(arr, 8, 228, move_name)
        rgb_frames.append(Image.fromarray(arr, "RGB").resize(
            (LOGICAL_W * SCALE, LOGICAL_H * SCALE), Image.NEAREST))

    # one palette for every frame, sorted so the bytes are stable
    colours_used = set()
    for image in rgb_frames:
        arr = np.asarray(image, dtype=np.uint8)
        keys = (arr[:, :, 0].astype(np.int32) << 16) | (arr[:, :, 1].astype(np.int32) << 8) | arr[:, :, 2]
        colours_used.update(int(k) for k in np.unique(keys))
    ordered = sorted(colours_used)
    if len(ordered) > 255:
        raise VideoError("too many colours for a GIF: %d" % len(ordered))
    lookup = {key: index for index, key in enumerate(ordered)}
    flat_palette = []
    for key in ordered:
        flat_palette.extend([(key >> 16) & 255, (key >> 8) & 255, key & 255])

    gif_frames = []
    for image in rgb_frames:
        arr = np.asarray(image, dtype=np.uint8)
        keys = (arr[:, :, 0].astype(np.int32) << 16) | (arr[:, :, 1].astype(np.int32) << 8) | arr[:, :, 2]
        indices = np.zeros(keys.shape, dtype=np.uint8)
        for key in np.unique(keys):
            indices[keys == key] = lookup[int(key)]
        pal = Image.fromarray(indices, "P")
        pal.putpalette(flat_palette)
        gif_frames.append(pal)

    gif_path = out_dir / "video.gif"
    gif_frames[0].save(gif_path, format="GIF", save_all=True, append_images=gif_frames[1:],
                       duration=PICTURE_MS, loop=0, optimize=False, disposal=1)
    # read the real GIF back: centiseconds quantise 86 ms to 80 ms, and the
    # frame count in the file is what video.json should report
    saved = Image.open(gif_path)
    frames_in_file = int(getattr(saved, "n_frames", len(gif_frames)))
    saved.seek(0)
    stored_ms = int(saved.info.get("duration", int(PICTURE_MS // 10) * 10))
    total_ms = frames_in_file * PICTURE_MS
    report = {
        "stage": "video",
        "width": LOGICAL_W * SCALE,
        "height": LOGICAL_H * SCALE,
        "milliseconds": PICTURE_MS,
        "stored_ms": stored_ms,
        "frames": frames_in_file,
        "total_ms": total_ms,
        "sky": sky_hex,
        "sky_name": sky_name,
        "sky_cost": sky_cost,
        "snow_dots": len(dots),
        "palette_colours": len(ordered),
        "moves": [{"move": m, "times": t, "x_from": a, "x_to": b} for m, t, a, b in SCRIPT],
        "seed": int(seed),
    }
    video_json = out_dir / "video.json"
    common.write_json(video_json, report)
    choices = [{
        "choice": "sky",
        "pick": sky_hex,
        "command": "%s, cost %.0f: brightness apart from the body, no black sky" % (sky_name, sky_cost),
        "why": "least cost; seed turns a tie",
        "options": [value for _name, value in common.SKY_CHOICES],
    }]
    return {
        "inputs": [str(input_path), str(sheet_path)],
        "outputs": {"video.gif": str(gif_path), "video.json": str(video_json)},
        "choices": choices,
        "warnings": [],
    }
