"""Percy's Flintlock sheet: frame 0 the 16x16 icon, frame 1 the muzzle flash (Gun card 2026-11-30).

Same hero triple as the knife (outline $0F, body $21, accent $31), one palette, no new colour. The sidecar is cut from
the knife's so every key the palette tests read is present, then the two frames are measured from the pixels.
Run: python -I art/make_gun_sheet.py, then python -I tools/sync_art.py
"""
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "game", "sprites_src", "weapons")
KNIFE = os.path.join(DST, "spr_pp_knife.json")
NAME = "spr_pp_percys_flintlock"
COL = {"O": (0, 0, 0, 255), "B": (60, 188, 252, 255), "A": (164, 228, 252, 255), ".": (0, 0, 0, 0)}
ICON = [
    "................",
    "................",
    "................",
    "...........OO...",
    "..OOOOOOOOOOOOO.",
    ".OBBBBBBBBBBBAO.",
    ".OAAAAAAAAAAAOO.",
    ".OOOOOOOOBOOO...",
    ".......OBBBO....",
    "......OBBBBO....",
    "......OBBBO.....",
    ".....OBBBBO.....",
    ".....OBBBO......",
    ".....OOOOO......",
    "................",
    "................",
]
FLASH = [
    "................",
    ".......OO.......",
    ".......AA.......",
    "..O....AA....O..",
    "...OA..AB..AO...",
    "....OAABBAAO....",
    ".....OBAABO.....",
    ".OAAAABAABAAAAO.",
    ".OAAAABAABAAAAO.",
    ".....OBAABO.....",
    "....OAABBAAO....",
    "...OA..AB..AO...",
    "..O....AA....O..",
    ".......AA.......",
    ".......OO.......",
    "................",
]


def main():
    sheet = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    for fi, rows in enumerate((ICON, FLASH)):
        for y, row in enumerate(rows):
            assert len(row) == 16
            for x, ch in enumerate(row):
                sheet.putpixel((fi * 16 + x, y), COL[ch])
    sheet.save(os.path.join(DST, NAME + ".png"))
    meta = json.load(open(KNIFE, encoding="utf-8"))
    details = []
    names = ["icon", "muzzle_flash"]
    notes = ["a flintlock pistol lying on its side: long barrel across the top, a pale rib along it, the hammer cocked, a curved grip hanging under the lock",
             "the flash of a shot: a four armed star with a pale core, drawn over the enemy slot for a few steps after each shot"]
    for fi, rows in enumerate((ICON, FLASH)):
        xs = [x for r in rows for x, ch in enumerate(r) if ch != "."]
        ys = [y for y, r in enumerate(rows) for ch in r if ch != "."]
        px = sum(1 for r in rows for ch in r if ch != ".")
        tiles = []
        for ty in range(2):
            for tx in range(2):
                cs = {ch for y in range(ty * 8, ty * 8 + 8) for ch in rows[y][tx * 8:tx * 8 + 8] if ch != "."}
                hexes = [h for k, h in (("O", "#000000"), ("B", "#3cbcfc"), ("A", "#a4e4fc")) if k in cs]
                tiles.append({"tile_x": tx, "tile_y": ty, "colours": len(hexes), "hex": hexes})
        details.append({
            "index": fi, "name": names[fi], "x": fi * 16, "y": 0, "w": 16, "h": 16, "tiles_w": 2, "tiles_h": 2,
            "sprite_objects": 4, "sprite_palette": "zander",
            "colours": {"outline": 15, "body": 33, "accent": 49},
            "hex": {"outline": "#000000", "body": "#3cbcfc", "accent": "#a4e4fc"},
            "opaque_pixels": px, "colour_count": 3,
            "bounds": {"x1": min(xs), "y1": min(ys), "x2": max(xs), "y2": max(ys)},
            "tiles": tiles, "note": notes[fi]})
    meta["name"] = NAME
    meta["title"] = "Percy's Flintlock: one 16x16 icon and one muzzle flash frame"
    meta["size"] = "32x16"
    meta["frames"] = 2
    meta["grid"] = {"cols": 2, "rows": 1, "cell_w": 16, "cell_h": 16, "sheet_w": 32, "sheet_h": 16}
    meta["frame_roles"] = {"icon": 0, "muzzle_flash": 1, "slash_frames": []}
    meta["max_sprite_objects_if_all_frames_on_screen"] = 8
    meta["layer_note"] = ("the sheet is an OVERLAY: frame 0 is the icon a menu draws on its paper, frame 1 is the muzzle flash "
                          "drawn over the enemy slot after a shot. tools/palette_synergy.py asks R1b for it as for the knife.")
    meta["built_by"] = "art/make_gun_sheet.py"
    meta["frames_detail"] = details
    json.dump(meta, open(os.path.join(DST, NAME + ".json"), "w", encoding="utf-8", newline="\n"), indent=2)
    print("wrote", NAME)


if __name__ == "__main__":
    main()
