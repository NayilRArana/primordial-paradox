"""make_r5_percy.py: build the Percy overworld sheet at 16x24, 8 frames.

R5 exception to the 16 px pin (BRIEF Round 4): at 16 tall the face, beard
and trident prongs cannot survive. Frame is 16 wide x 24 tall, sheet 128x24.
Figure bottom anchored in the frame so feet line up with 16 tall people when
drawn with a PP_PERCY_DY offset of -8. Conversion is the R4 one: per
character palette from the source colours (navy, white shirt, ginger beard,
skin, trident grey), nearest neighbour pixel grid downscale only, per tile
local merging only, nes_check legal. The source trident top reaches the
figure forehead, so the whole figure bbox is fitted to the frame.
"""
import json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_r3_art as m
import sprite_pipe
from PIL import Image

PALETTE = [
    (0x00, 0x40, 0x58), (0x00, 0x00, 0xBC), (0x00, 0x00, 0x00),
    (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0), (0xFC, 0xFC, 0xFC),
    (0xBC, 0xBC, 0xBC),
]

FRAME_W = 16
FRAME_H = 24

TARGET = dict(m.TARGETS["r07-percy-ow"])
TARGET["frame_w"] = FRAME_W
TARGET["frame_h"] = FRAME_H
TARGET["note"] = ("Percy overworld sheet in the accepted battle style. "
                  "16x24 frames (R5 exception to the 16 px pin: face, beard "
                  "and trident prongs cannot survive 16 px). Frame order "
                  "matches pp_world_dir_row: down idle, down walk, up idle, "
                  "up walk, right idle, right walk, left idle, left walk. "
                  "Down carries the hand placed face pixels, up is the back "
                  "of head and shoulders with no face pixels, right is a "
                  "side profile, left mirrors right. Walk frame is the "
                  "sprite_pipe bob. Every frame opaque bbox keeps at least "
                  "1 px margin inside the 16x24 frame, feet bottom anchored "
                  "one row above the frame edge, drawn with PP_PERCY_DY "
                  "-8 so feet line up with 16 tall people.")

SKIN = (0xF0, 0xD0, 0xB0)
BROWN = (0x50, 0x30, 0x00)
BLACK = (0x00, 0x00, 0x00)
GREY = (0xBC, 0xBC, 0xBC)


def fit_margin(frame, bottom=23):
    """Crop to the opaque bbox, shrink to fit a 14x22 box (1 px margin on
    every side of the 16x24 frame), centre horizontally and anchor the
    bottom at the given exclusive row. The idle bottom is 23, so the feet
    sit one row above the last frame row. A walk frame is passed bottom 22,
    so the bob lift survives the fit instead of being undone by it."""
    rgba = frame.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        return rgba
    cut = rgba.crop(bbox)
    scale = min(14 / float(cut.width), 22 / float(cut.height), 1.0)
    if scale < 1.0:
        size = (max(1, int(round(cut.width * scale))),
                max(1, int(round(cut.height * scale))))
        cut = cut.resize(size, Image.Resampling.NEAREST)
    out = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    out.paste(cut, ((rgba.width - cut.width) // 2, bottom - cut.height))
    return out


def head_bbox(frame):
    """BBox of the hair and skin pixels in the top half of the frame."""
    px = frame.load()
    xs, ys = [], []
    for y in range(frame.height // 2):
        for x in range(frame.width):
            if px[x, y][3] > 128 and px[x, y][:3] in (SKIN, BROWN):
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return (min(xs), min(ys), max(xs), max(ys))


def make_up(base):
    """The back of head and shoulders: the hair and skin head block is
    filled with brown hair mass, so no skin or eye pixel remains on it.
    Body and trident are untouched, so the grey shaft stays visible."""
    out = base.copy()
    box = head_bbox(base)
    if box is None:
        return out
    x0, y0, x1, y1 = box
    px = out.load()
    for y in range(y0, y1 + 2):
        for x in range(x0, x1 + 1):
            if px[x, y][3] > 128:
                px[x, y] = BROWN + (255,)
    return out


def make_right(base):
    """A side profile: hair mass on the back half of the head block, skin
    on the front half, one eye pixel at the front, beard colour under the
    front of the chin. Body and trident are untouched."""
    out = base.copy()
    box = head_bbox(base)
    if box is None:
        return out
    x0, y0, x1, y1 = box
    src = base.load()
    px = out.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if src[x, y][3] <= 128:
                continue
            px[x, y] = (BROWN if x <= x0 + 1 else SKIN) + (255,)
    eye_y = (y0 + y1) // 2
    if px[x1 - 1, eye_y][3] > 128:
        px[x1 - 1, eye_y] = BLACK + (255,)
    for x in (x1 - 1, x1):
        if y1 + 1 < out.height and px[x, y1 + 1][3] > 128:
            px[x, y1 + 1] = BROWN + (255,)
    return out


def bottom_anchor(frame):
    """Kept for callers of the old name: the same fit, feet one row up."""
    return fit_margin(frame)


def hand_face(frame):
    """Hand placed face pixels, stated plainly. The downscale smears the
    eyes into skin and merges the beard into the hair, so the down frame
    gets explicit pixels placed relative to the fitted head block: two
    black eye pixels on the face row and a ginger beard mass on the lower
    face and chin, skin kept between and below the eyes. These are
    authored pixels in the builder, not generated detail. Down only."""
    box = head_bbox(frame)
    if box is None:
        return frame
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    # Eye row is one below the hair top row, beard row one below that:
    # both stay in the top 8 row tile, where brown hair already lives, so
    # the per tile solver has no reason to merge the beard away.
    eye_y = y0 + 1
    black = BLACK + (255,)
    ginger = BROWN + (255,)
    for x in (cx - 1, cx + 1):
        frame.putpixel((x, eye_y), black)
    # Beard mass stays in the right top tile with the eyes, where brown
    # hair already lives, and leaves the left head skin alone so the face
    # keeps its skin pixels in the top third.
    for x in (cx + 1, x1 - 1):
        frame.putpixel((x, eye_y + 1), ginger)
    # Chin row: only where the base already carries brown, so this adds
    # no new colour to the middle tile.
    if frame.getpixel((x1 - 1, eye_y + 2))[:3] == BROWN:
        frame.putpixel((x1 - 1, eye_y + 2), ginger)
    return frame


def walk_frame(idle):
    """The bob walk frame: one pixel up, quantised and tile enforced, then
    fitted with its bottom one row higher so the lift is preserved."""
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(idle), PALETTE, max_colours=7)
    step = m._enforce_local(step)
    return fit_margin(step, bottom=22)


def main():
    art_path = os.path.join(m.ART, "r07_percy_ow.png")
    image = m.read_concept(art_path)
    base = m.make_frame(image, (FRAME_W, FRAME_H), PALETTE, max_colours=7)
    base = fit_margin(base)
    down0 = hand_face(base.copy())
    up0 = make_up(base)
    right0 = make_right(base)
    frames = [
        down0, walk_frame(down0),
        up0, walk_frame(up0),
        right0, walk_frame(right0),
    ]
    frames.append(frames[4].transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    frames.append(frames[5].transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    sheet = Image.new("RGBA", (128, FRAME_H), (0, 0, 0, 0))
    for index, frame in enumerate(frames):
        sheet.paste(frame, (index * FRAME_W, 0))
    dominant_before = m._dominant(sheet)
    sheet = m._enforce_local(sheet)
    dominant_after = m._dominant(sheet)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        sheet = m._recolour(sheet, dominant_after, dominant_before)
    beauty = m.check_image(sheet)
    print("percy_ow_r3 128x24 colours=%s ok=%s" % (beauty.get("colours"), beauty.get("ok")))
    assert beauty.get("ok"), beauty
    png = os.path.join(TARGET["folder"], TARGET["name"] + ".png")
    sheet.save(png)
    with open(os.path.join(TARGET["folder"], TARGET["name"] + ".json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(m.sidecar(TARGET), fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.makedirs(m.DST_ART, exist_ok=True)
    shutil.copy2(png, os.path.join(m.DST_ART, TARGET["name"] + ".png"))
    import sync_art
    entries = sync_art.source_entries()
    with open(os.path.join(m.DST_ART, sync_art.INDEX), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(sync_art.index_text(entries))
    print("wired percy_ow_r3, mirror index %d animations" % len(entries))

if __name__ == "__main__":
    main()
