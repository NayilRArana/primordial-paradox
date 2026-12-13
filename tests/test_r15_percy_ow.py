"""R15 Percy overworld sheet: frame order, margins and distinct directions.

The engine reads the sheet as down idle, down walk, up idle, up walk,
right idle, right walk, left idle, left walk (pp_world_dir_row in
pp_overworld.gml). The old sheet pasted the down pose into the up and
right slots and let the opaque bbox touch every frame edge.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

SKIN = (0xF0, 0xD0, 0xB0)
BROWN = (0x50, 0x30, 0x00)
BLACK = (0x00, 0x00, 0x00)
FRAME_W = 16
FRAME_H = 24
IDLE = {"down": 0, "up": 2, "right": 4, "left": 6}
WALK = {"down": 1, "up": 3, "right": 5, "left": 7}


def sheet():
    return Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png").convert("RGBA")


def frame(im, index):
    return im.crop((index * FRAME_W, 0, index * FRAME_W + FRAME_W, FRAME_H))


def test_sheet_is_128x24_with_16x24_frames_in_sidecar():
    meta = json.loads((ROOT / "game/sprites_src/chars/percy_ow_r3.json").read_text())
    assert (meta["frame_w"], meta["frame_h"], meta["frames"]) == (16, 24, 8), meta
    assert sheet().size == (128, 24)


def test_every_frame_bbox_inside_frame_with_margin():
    im = sheet()
    for index in range(8):
        bbox = frame(im, index).getchannel("A").getbbox()
        assert bbox is not None, index
        x0, y0, x1, y1 = bbox
        assert x0 >= 1 and y0 >= 1, (index, bbox)
        assert x1 <= FRAME_W - 1 and y1 <= FRAME_H - 1, (index, bbox)
    # Idle feet bottom anchored one row above the frame edge, walk one
    # row higher again (the bob lift), never on the last row.
    for index in IDLE.values():
        assert frame(im, index).getchannel("A").getbbox()[3] == 23, index
    for index in WALK.values():
        assert frame(im, index).getchannel("A").getbbox()[3] == 22, index


def test_four_idle_frames_are_pairwise_different_poses():
    im = sheet()
    blobs = {name: frame(im, index).tobytes() for name, index in IDLE.items()}
    names = list(IDLE)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            assert blobs[names[i]] != blobs[names[j]], (names[i], names[j])
    assert blobs["up"] != blobs["down"]
    assert blobs["right"] != blobs["down"]
    # Left mirrors right, idle and walk.
    right = frame(im, IDLE["right"])
    left = frame(im, IDLE["left"])
    assert left.tobytes() == right.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()
    right_walk = frame(im, WALK["right"])
    left_walk = frame(im, WALK["left"])
    assert left_walk.tobytes() == right_walk.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()


def test_up_has_no_face_pixels_and_right_is_a_profile():
    im = sheet()
    up = frame(im, IDLE["up"])
    up_px = up.load()
    up_skin = sum(1 for y in range(12) for x in range(16)
                  if up_px[x, y][3] > 128 and up_px[x, y][:3] == SKIN)
    up_black = sum(1 for y in range(12) for x in range(16)
                   if up_px[x, y][3] > 128 and up_px[x, y][:3] == BLACK)
    # r5 (2026-12-12): the chibi style has one black outline round the head, so only skin is forbidden on the back view.
    assert up_skin == 0, (up_skin, up_black)
    right = frame(im, IDLE["right"])
    right_px = right.load()
    right_skin = sum(1 for y in range(12) for x in range(16)
                     if right_px[x, y][3] > 128 and right_px[x, y][:3] == SKIN)
    assert right_skin >= 3, right_skin


def test_down_frame_carries_hand_placed_eye_and_beard_pixels():
    im = sheet()
    down = frame(im, IDLE["down"])
    px = down.load()
    eyes = sum(1 for y in range(8) for x in range(16)
               if px[x, y][3] > 128 and px[x, y][:3] == BLACK)
    assert eyes >= 1, eyes
    skin_rows = [y for y in range(24) for x in range(16)
                 if px[x, y][3] > 128 and px[x, y][:3] == SKIN]
    first_skin = min(skin_rows)
    beard = sum(1 for y in range(first_skin + 1, 12) for x in range(16)
                if px[x, y][3] > 128 and px[x, y][:3] == BROWN)
    assert beard >= 2, (first_skin, beard)


def test_frame_order_matches_pp_world_dir_row():
    src = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(errors="ignore")
    order = re.findall(r'case "(down|up|right|left)":\s+return (\d);', src)
    assert order == [("down", "0"), ("up", "1"), ("right", "2"), ("left", "3")], order
    # Idle index is direction row times two, walk adds one.
    assert IDLE == {"down": 0, "up": 2, "right": 4, "left": 6}
    assert WALK == {"down": 1, "up": 3, "right": 5, "left": 7}
