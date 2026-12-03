"""Build contact-r5-percy.png: source beside wired Percy 4x, Zander 4x, labelled."""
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
WIRED_H = 24 * 4
panels = []
src = Image.open(os.path.join(R2, "art", "r07_percy_ow.png")).convert("RGB")
scale = WIRED_H / src.height
src = src.resize((int(src.width * scale), WIRED_H), Image.Resampling.NEAREST)
panels.append(("PERCY OW source", src))
percy = Image.open(os.path.join(ROOT, "game/sprites_src/chars/percy_ow_r3.png")).convert("RGB")
percy_frame = percy.crop((0, 0, 16, 24)).resize((64, 96), Image.Resampling.NEAREST)
panels.append(("PERCY OW wired 4x (16x24)", percy_frame))
zander = Image.open(os.path.join(ROOT, "game/sprites_src/chars/zander_ow_v2.png")).convert("RGB")
z_frame = zander.crop((0, 0, 16, 16)).resize((64, 64), Image.Resampling.NEAREST)
panels.append(("ZANDER OW wired 4x (16x16, for scale)", z_frame))
for j, (label, im) in enumerate(panels):
    x = 8 + j * 376 + (360 - im.width) // 2
    sheet.paste(im, (x, 40 + (240 - im.height) // 2))
    d.text((8 + j * 376 + 4, 8), label, fill=(255, 255, 0), font=font)
out = os.path.join(R2, "contact-r5-percy.png")
sheet.save(out)
print("wrote", out, sheet.size)
