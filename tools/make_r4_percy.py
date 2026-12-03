"""make_r4_percy.py: build the Percy overworld sheet at 16x16, 8 frames.

Percy stays 16x16 because every overworld person sheet is pinned to 16 px
tall by test_quay_collision and the hero and sailor sheets are 16x16. The
fix is conversion quality: per-character palette from the source colours
(navy, white shirt, ginger beard, skin, trident grey), nearest neighbour
pixel grid downscale only, per-tile local merging only, nes_check legal.
The source trident is taller than the figure, so the figure bbox is found
from the segment mask and the trident is kept but the figure is fitted to
the full 16x16 frame.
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

def main():
    art_path = os.path.join(m.ART, "r07_percy_ow.png")
    image = m.read_concept(art_path)
    base = m.make_frame(image, (16, 16), PALETTE, max_colours=7)
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(base), PALETTE, max_colours=7)
    step = m._enforce_local(step)
    left0 = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left1 = step.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sheet = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    for index, frame in enumerate([base, step, base, step, base, step, left0, left1]):
        sheet.paste(frame, (index * 16, 0))
    dominant_before = m._dominant(sheet)
    sheet = m._enforce_local(sheet)
    dominant_after = m._dominant(sheet)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        sheet = m._recolour(sheet, dominant_after, dominant_before)
    beauty = m.check_image(sheet)
    print("percy_ow_r3 128x16 colours=%s ok=%s" % (beauty.get("colours"), beauty.get("ok")))
    assert beauty.get("ok"), beauty
    target = m.TARGETS["r07-percy-ow"]
    png = os.path.join(target["folder"], target["name"] + ".png")
    sheet.save(png)
    with open(os.path.join(target["folder"], target["name"] + ".json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(m.sidecar(target), fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.makedirs(m.DST_ART, exist_ok=True)
    shutil.copy2(png, os.path.join(m.DST_ART, target["name"] + ".png"))
    import sync_art
    entries = sync_art.source_entries()
    with open(os.path.join(m.DST_ART, sync_art.INDEX), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(sync_art.index_text(entries))
    print("wired percy_ow_r3, mirror index %d animations" % len(entries))

if __name__ == "__main__":
    main()
