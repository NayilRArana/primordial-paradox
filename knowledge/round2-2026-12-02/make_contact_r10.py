"""Build contact-r10.png from rendered map frames."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
try:
    font = ImageFont.truetype("arial.ttf", 18)
except Exception:
    font = ImageFont.load_default()
frames = [
    ("southampton_town_quay (output/quay_block_preview)", os.path.join(ROOT, "output/quay_block_preview.png")),
    ("drive_m4_corridor (output/drive_corridor_preview)", os.path.join(ROOT, "output/drive_corridor_preview.png")),
    ("wessex_lane_montefiore (render_map_shot)", os.path.join(R2, "r10-frames/wessex_lane_montefiore.png")),
    ("southampton_high_street (render_map_shot)", os.path.join(R2, "r10-frames/southampton_high_street.png")),
    ("wessex_lane_montefiore_court (render_map_shot)", os.path.join(R2, "r10-frames/wessex_lane_montefiore_court.png")),
    ("halls_car_park (render_map_shot)", os.path.join(R2, "r10-frames/halls_car_park.png")),
]
cell_w, cell_h = 560, 420
sheet = Image.new("RGB", (cell_w * 2 + 24, cell_h * 3 + 16), (16, 16, 20))
d = ImageDraw.Draw(sheet)
for i, (label, path) in enumerate(frames):
    if not os.path.exists(path):
        print("MISSING", path)
        continue
    im = Image.open(path).convert("RGB")
    scale = min((cell_w - 16) / im.width, (cell_h - 48) / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.Resampling.NEAREST)
    x = 8 + (i % 2) * (cell_w + 8) + (cell_w - nw) // 2
    y = 8 + (i // 2) * cell_h + 32 + (cell_h - 48 - nh) // 2
    sheet.paste(im, (x, y))
    d.text((8 + (i % 2) * (cell_w + 8) + 4, 8 + (i // 2) * cell_h + 4), label, fill=(255, 255, 0), font=font)
out = os.path.join(R2, "contact-r10.png")
sheet.save(out)
print("wrote", out, sheet.size)
