"""Build contact-r7.png: source beside wired in-game frame at 4x, plus the
pirate frame composited on the real ship deck battle background."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
try:
    font = ImageFont.truetype("arial.ttf", 20)
except Exception:
    font = ImageFont.load_default()

def fit(im, box_w, box_h):
    scale = min(box_w / im.width, box_h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    return im.resize((nw, nh), Image.Resampling.NEAREST)

cell_w, cell_h = 560, 420
sheet = Image.new("RGB", (cell_w * 2 + 24, cell_h * 3 + 16), (16, 16, 20))
d = ImageDraw.Draw(sheet)

# Row 0: boss stance source vs wired
pairs = [
    ("BOSS STANCE source", os.path.join(R2, "art", "r14_boss_stance.png"),
     "BOSS STANCE wired 4x", os.path.join(ROOT, "game/sprites_src/boss/boss_stance_r3.png")),
]
for i, (sl, sp, wl, wp) in enumerate(pairs):
    y0 = 8 + i * cell_h
    for j, (label, path) in enumerate(((sl, sp), (wl, wp))):
        im = fit(Image.open(path).convert("RGB"), cell_w - 16, cell_h - 48)
        x = 8 + j * (cell_w + 8) + (cell_w - im.width) // 2
        y = y0 + 32 + (cell_h - 48 - im.height) // 2
        sheet.paste(im, (x, y))
        d.text((8 + j * (cell_w + 8) + 4, y0 + 4), label, fill=(255, 255, 0), font=font)

# Row 1: pirate source vs wired frame0 only, 4x
y0 = 8 + cell_h
src = Image.open(os.path.join(R2, "art", "r07_morgan_pirate.png")).convert("RGB")
im = fit(src, cell_w - 16, cell_h - 48)
sheet.paste(im, (8 + (cell_w - im.width) // 2, y0 + 32 + (cell_h - 48 - im.height) // 2))
d.text((12, y0 + 4), "MORGAN PIRATE source", fill=(255, 255, 0), font=font)
wired = Image.open(os.path.join(ROOT, "game/sprites_src/enemies/morgan_pirate_big.png")).convert("RGBA")
frame0 = wired.crop((0, 0, 64, 80))
big = frame0.resize((256, 320), Image.Resampling.NEAREST)
sheet.paste(big, (8 + (cell_w + 8) + (cell_w - 256) // 2, y0 + 32 + (cell_h - 48 - 320) // 2), big)
d.text((8 + (cell_w + 8) + 4, y0 + 4), "MORGAN PIRATE wired frame0 4x", fill=(255, 255, 0), font=font)

# Row 2: pirate frame0 on real battle background (ship deck, black sky area)
y0 = 8 + 2 * cell_h
bg = Image.open(os.path.join(ROOT, "game/sprites_src/bg/bg_battle_ship_deck.png")).convert("RGBA")
bg = bg.resize((512, 336), Image.Resampling.NEAREST)
sheet.paste(bg.convert("RGB"), (8, y0 + 32))
d.text((12, y0 + 4), "PIRATE on bg_battle_ship_deck (real battle bg)", fill=(255, 255, 0), font=font)
# enemy slot approx centre, drawn 2x like battle (64x80 at 2x = 128x160 in 256 field, scaled here)
slot = frame0.resize((256, 320), Image.Resampling.NEAREST)
sheet.paste(slot, (8 + 128, y0 + 44), slot)
d.text((12, y0 + cell_h - 24), "hat outline BCBCBC visible on black sky", fill=(255, 255, 255), font=font)

out = os.path.join(R2, "contact-r7.png")
sheet.save(out)
print("wrote", out, sheet.size)
