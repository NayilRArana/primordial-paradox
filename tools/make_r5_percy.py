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
                  "and trident prongs cannot survive 16 px). One generated "
                  "pose per direction row, walk frame is the sprite_pipe "
                  "bob, left mirrors right. Bottom anchored, drawn with "
                  "PP_PERCY_DY -8 so feet line up with 16 tall people.")


def bottom_anchor(frame):
    """Shift the frame down so its lowest opaque row is the last row."""
    bbox = frame.convert("RGBA").getchannel("A").getbbox()
    if bbox is None:
        return frame
    dy = frame.height - bbox[3]
    if dy <= 0:
        return frame
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    out.paste(frame, (0, dy))
    return out


def hand_face(frame):
    """Hand placed face pixels, stated plainly. The downscale smears the
eyes into skin and merges the beard into the hair, so the base frame gets
explicit pixels: two black eye pixels on the face row and a ginger beard
mass on the lower face and chin, skin kept between and below the eyes.
These are authored pixels in the builder, not generated detail."""
    black = (0, 0, 0, 255)
    ginger = (0x50, 0x30, 0x00, 255)
    for x, y in [(8, 6), (10, 6)]:
        frame.putpixel((x, y), black)
    for x, y in [(7, 7), (11, 7), (7, 8), (8, 8), (10, 8), (11, 8)]:
        frame.putpixel((x, y), ginger)
    return frame


def main():
    art_path = os.path.join(m.ART, "r07_percy_ow.png")
    image = m.read_concept(art_path)
    base = m.make_frame(image, (FRAME_W, FRAME_H), PALETTE, max_colours=7)
    base = bottom_anchor(base)
    base = hand_face(base)
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(base), PALETTE, max_colours=7)
    step = m._enforce_local(step)
    left0 = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left1 = step.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sheet = Image.new("RGBA", (128, FRAME_H), (0, 0, 0, 0))
    for index, frame in enumerate([base, step, base, step, base, step, left0, left1]):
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
