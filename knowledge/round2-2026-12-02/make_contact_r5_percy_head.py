"""Build contact-r5-percy-head.png: tight head zoom for vision judgement."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = "D:/AI Agent Automations/Shared/projects/primordial-paradox"
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
try:
    font = ImageFont.truetype("arial.ttf", 20)
except Exception:
    font = ImageFont.load_default()
sheet = Image.new("RGB", (900, 340), (16, 16, 20))
d = ImageDraw.Draw(sheet)
percy = Image.open(os.path.join(ROOT, "game/sprites_src/chars/percy_ow_r3.png")).convert("RGB")
full = percy.crop((0, 0, 16, 24)).resize((64, 96), Image.Resampling.NEAREST)
head = percy.crop((4, 2, 14, 12)).resize((80, 80), Image.Resampling.NEAREST)
zander = Image.open(os.path.join(ROOT, "game/sprites_src/chars/zander_ow_v2.png")).convert("RGB")
zhead = zander.crop((2, 0, 14, 9)).resize((96, 72), Image.Resampling.NEAREST)
panels = [("PERCY full 4x", full), ("PERCY head 8x", head), ("ZANDER head 8x", zhead)]
for j, (label, im) in enumerate(panels):
    x = 8 + j * 296 + (280 - im.width) // 2
    sheet.paste(im, (x, 40))
    d.text((8 + j * 296 + 4, 8), label, fill=(255, 255, 0), font=font)
out = os.path.join(R2, "contact-r5-percy-head.png")
sheet.save(out)
print("wrote", out, sheet.size)
