"""Phase N item 5 (2026-12-13): the dodge heart must read as the targeted character. Zander's heart is blue; Percy's was blue and cyan (too close),
so Percy's becomes red and orange (NES palette entries 248,56,0 and 252,160,68). Idempotent."""
from pathlib import Path
from PIL import Image

P = Path(__file__).resolve().parents[1] / "game" / "sprites_src" / "bullets" / "spr_pp_soul_percy.png"
MAP = {(0, 88, 248): (248, 56, 0), (0, 232, 216): (252, 160, 68)}
im = Image.open(P).convert("RGBA")
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if a and (r, g, b) in MAP:
            px[x, y] = MAP[(r, g, b)] + (255,)
im.save(P)
print("percy soul recoloured")
