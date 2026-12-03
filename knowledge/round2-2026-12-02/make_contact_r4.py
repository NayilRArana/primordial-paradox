"""Build contact-r4.png: source beside in-game wired frame at 4x, labelled."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
pairs = [
    ("BOSS STANCE source", os.path.join(R2, "art", "r14_boss_stance.png"),
     "BOSS STANCE wired 4x", os.path.join(ROOT, "game/sprites_src/boss/boss_stance_r3.png")),
    ("MORGAN NAVY source (no clipboard)", os.path.join(R2, "art", "r4_morgan_navy.png"),
     "MORGAN NAVY wired 4x", os.path.join(ROOT, "game/sprites_src/enemies/morgan_navy_big.png")),
    ("MORGAN PIRATE source", os.path.join(R2, "art", "r07_morgan_pirate.png"),
     "MORGAN PIRATE wired 4x", os.path.join(ROOT, "game/sprites_src/enemies/morgan_pirate_big.png")),
]
try:
    font = ImageFont.truetype("arial.ttf", 20)
except Exception:
    font = ImageFont.load_default()
cell_w, cell_h = 560, 420
sheet = Image.new("RGB", (cell_w * 2 + 24, cell_h * 3 + 16), (16, 16, 20))
d = ImageDraw.Draw(sheet)
for i, (sl, sp, wl, wp) in enumerate(pairs):
    y0 = 8 + i * cell_h
    for j, (label, path) in enumerate(((sl, sp), (wl, wp))):
        im = Image.open(path).convert("RGB")
        # fit into cell keeping aspect, nearest neighbour
        scale = min((cell_w - 16) / im.width, (cell_h - 48) / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im = im.resize((nw, nh), Image.Resampling.NEAREST)
        x = 8 + j * (cell_w + 8) + (cell_w - nw) // 2
        y = y0 + 32 + (cell_h - 48 - nh) // 2
        sheet.paste(im, (x, y))
        d.text((8 + j * (cell_w + 8) + 4, y0 + 4), label, fill=(255, 255, 0), font=font)
out = os.path.join(R2, "contact-r4.png")
sheet.save(out)
print("wrote", out, sheet.size)
