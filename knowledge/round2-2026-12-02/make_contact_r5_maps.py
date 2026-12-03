"""Build contact-r5-maps.png: one labelled in-game frame per map phase."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = "D:/AI Agent Automations/Shared/projects/primordial-paradox"
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
FRAMES = os.path.join(R2, "r5-frames")
try:
    font = ImageFont.truetype("arial.ttf", 18)
except Exception:
    font = ImageFont.load_default()
PHASES = ["ship_small", "ship_cabin", "quay", "quay_dock_office", "drive_west",
          "drive_east", "montefiore", "high_street", "court", "halls_car_park"]
panels = []
for phase in PHASES:
    path = os.path.join(FRAMES, phase + "_002_arrival.png")
    if not os.path.isfile(path):
        path = os.path.join(FRAMES, phase + "_001_title_after_legs.png")
    if not os.path.isfile(path):
        continue
    im = Image.open(path).convert("RGB")
    im.thumbnail((360, 240))
    panels.append((phase, im))
print("panels", [p[0] for p in panels])
cols = 3
cell_w, cell_h = 372, 272
rows = (len(panels) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell_w, max(rows, 1) * cell_h), (16, 16, 20))
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(panels):
    x = (i % cols) * cell_w + 6
    y = (i // cols) * cell_h + 30
    sheet.paste(im, (x, y))
    d.text((x, y - 24), label, fill=(255, 255, 0), font=font)
out = os.path.join(R2, "contact-r5-maps.png")
sheet.save(out)
print("wrote", out, sheet.size)
