"""Build contact-r4-percy.png: Percy source beside wired 4x, labelled."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
try:
    font = ImageFont.truetype("arial.ttf", 20)
except Exception:
    font = ImageFont.load_default()
sheet = Image.new("RGB", (1144, 320), (16, 16, 20))
d = ImageDraw.Draw(sheet)
for j, (label, path) in enumerate((
    ("PERCY OW source", os.path.join(R2, "art", "r07_percy_ow.png")),
    ("PERCY OW wired 4x (16x16)", os.path.join(ROOT, "game/sprites_src/chars/percy_ow_r3.png")),
    ("ZANDER OW wired 4x (16x16, for scale)", os.path.join(ROOT, "game/sprites_src/chars/zander_ow_v2.png")),
)):
    im = Image.open(path).convert("RGB")
    scale = min(520 / im.width, 240 / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.Resampling.NEAREST)
    x = 8 + j * 376 + (360 - nw) // 2
    sheet.paste(im, (x, 40 + (240 - nh) // 2))
    d.text((8 + j * 376 + 4, 8), label, fill=(255, 255, 0), font=font)
out = os.path.join(R2, "contact-r4-percy.png")
sheet.save(out)
print("wrote", out, sheet.size)
