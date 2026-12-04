"""make_zander_battle_fit.py (R13 correction of Round 12).

Nayil (2026-12-03 22:19): Zander battlesprite is an old terrible non
Castlevania version, and he does not fit inside his textbox.

Round 12 restored the c224e91 sheet (test pin a77dcd50...), but the vision
judge on knowledge/round2-2026-12-02/contact-r12-zander-candidates.png
shows that sheet is a flat monochrome silhouette (top strip, 3 blues), the
exact failure of the earlier visible test finding. The only sheet that is
legibly Castlevania style is the R9 sheet (1375 bytes, blonde hair visible,
blue tunic, scarf), saved as zander_r9_retired.png in the R2 folder.

So: reinstate the R9 sheet, but fix the real fit defect. R9 frames touch
x=24 (the right edge of the 24x32 slot) and the death frame spans 0..24,
so the sprite touches the plate frame. This script repositions each frame's
content (with a nearest neighbour scale only when the content is wider than
the margin) so every bbox sits within 1..23, and fails loudly otherwise.

The R9 generator stays retired; this is a one-off conversion from the saved
retired sheet.
"""
import hashlib
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
R2 = ROOT / "knowledge" / "round2-2026-12-02"
SRC = R2 / "zander_r9_retired.png"
DST = ROOT / "game" / "sprites_src" / "chars" / "zander_battle.png"
SLOT_W, SLOT_H = 24, 32
MARGIN = 1
MAX_W = SLOT_W - 2 * MARGIN  # 22 usable px
NEAREST = Image.Resampling.NEAREST


def fit_frame(im, idx):
    src = im.crop((idx * SLOT_W, 0, idx * SLOT_W + SLOT_W, SLOT_H))
    bbox = src.getchannel("A").getbbox()
    if bbox is None:
        raise SystemExit("frame %d is empty" % idx)
    x0, y0, x1, y1 = bbox
    piece = src.crop((x0, y0, x1, y1))
    if x1 - x0 > MAX_W:
        scale = MAX_W / (x1 - x0)
        nw = MAX_W
        nh = max(1, int(round((y1 - y0) * scale)))
        piece = piece.resize((nw, nh), NEAREST)
    out = Image.new("RGBA", (SLOT_W, SLOT_H), (0, 0, 0, 0))
    px = (SLOT_W - piece.width) // 2
    py = SLOT_H - piece.height
    out.alpha_composite(piece, dest=(px, py))
    return out


def main():
    im = Image.open(SRC).convert("RGBA")
    raw = SRC.read_bytes()
    print("source", SRC, "size", im.size, "sha256", hashlib.sha256(raw).hexdigest())
    if im.height != SLOT_H:
        raise SystemExit("source height is %r, expected %d" % (im.height, SLOT_H))
    n = im.width // SLOT_W
    frames = [fit_frame(im, i) for i in range(n)]
    sheet = Image.new("RGBA", (n * SLOT_W, SLOT_H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.alpha_composite(f, dest=(i * SLOT_W, 0))
    ok = True
    for i in range(n):
        bb = sheet.crop((i * SLOT_W, 0, i * SLOT_W + SLOT_W, SLOT_H)).getchannel("A").getbbox()
        inside = bb is not None and bb[0] >= MARGIN and bb[2] <= SLOT_W - MARGIN
        print("frame", i, "bbox", bb, "fits", inside)
        ok = ok and inside
    if not ok:
        raise SystemExit("a frame still does not fit the 24x32 slot")
    DST.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(DST)
    print("wrote", DST, "size", sheet.size, "sha256", hashlib.sha256(DST.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
