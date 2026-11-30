#!/usr/bin/env python3
"""render_level_pass.py: before and after frames of the level pass, captioned with the real place (OSM, ODbL)."""
import io, json, os, re
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "level_pass_2026-10-27")
T = 16
def load(p): return json.load(io.open(p, encoding="utf-8-sig"))
quay_sheet = Image.open(os.path.join(ROOT, "game", "sprites_src", "env", "quay", "quay_tiles.png")).convert("RGBA")
ship_sheet = Image.open(os.path.join(ROOT, "game", "sprites_src", "env", "ts_ship.png")).convert("RGBA")
gml = io.open(os.path.join(ROOT, "game", "scripts", "pp_map_tile", "pp_map_tile.gml"), encoding="utf-8-sig").read()
QUAY = {m.group(1): int(m.group(2)) for m in re.finditer(r'\{ ch: "(.)", gid: (\d+),', gml.split("pp_map_tile_rows_ship")[0])}
SHIP = {"#": 8, ".": 2, "D": 13, "H": 13, "C": 21, "P": 18, "G": 3}
def tile(sheet, cols, gid):
    x, y = (gid % cols) * T, (gid // cols) * T
    return sheet.crop((x, y, x + T, y + T))
def draw_room(room, table, sheet, cols, office=False):
    w, h = room["width"], room["height"]
    im = Image.new("RGBA", (w * T, h * T), (15, 15, 20, 255))
    for y, row in enumerate(room["tiles"]):
        for x, ch in enumerate(row):
            gid = table.get(ch)
            if office and ch == ".": gid = 18
            if gid is not None: im.paste(tile(sheet, cols, gid), (x * T, y * T))
    return im
def caption(im, text, scale):
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    out = Image.new("RGB", (im.width, im.height + 22), (0, 0, 0)); out.paste(im.convert("RGB"), (0, 0))
    ImageDraw.Draw(out).text((4, im.height + 5), text, fill=(235, 235, 235)); return out
before = {m["id"]: m for m in load(os.path.join(OUT, "all_before.json"))["maps"]}
after = {m["id"]: m for m in load(os.path.join(ROOT, "data", "maps", "all.json"))["maps"]}
shots = []
def view(im, vx, vy): return im.crop((vx * T, vy * T, vx * T + 256, vy * T + 240))
for name, vx, vy, real in [("quay_north_arrival", 3, 0, "Town Quay north end by the Register Office and Dancing Man, Southampton"),
                           ("quay_yard_landmarks", 14, 8, "Canute's Palace and the Watergate Ruin, Town Quay, Southampton"),
                           ("quay_office_front", 10, 17, "Town Quay Offices and Red Funnel Terminal 1, Southampton"),
                           ("quay_pier", 8, 34, "Town Quay pier, Southampton")]:
    b = view(draw_room(before["southampton_town_quay"], QUAY, quay_sheet, 8), vx, vy)
    a = view(draw_room(after["southampton_town_quay"], QUAY, quay_sheet, 8), vx, vy)
    shots.append((name, b, a, real))
for rid, real, tb, sh, cols, off in [("quay_dock_office", "Town Quay Offices interior, Southampton (way/78348527)", QUAY, quay_sheet, 8, True),
                                     ("ship_cabin", "Fictional warship at Town Quay pier (no real place)", SHIP, ship_sheet, 16, False)]:
    b = draw_room(before[rid], tb, sh, cols, off); a = draw_room(after[rid], tb, sh, cols, off)
    shots.append((rid, b, a, real))
panels = []
for name, b, a, real in shots:
    cb, ca = caption(b, "BEFORE " + name, 2), caption(a, "AFTER  " + name + " | " + real, 2)
    pair = Image.new("RGB", (cb.width + ca.width + 8, max(cb.height, ca.height)), (40, 40, 40))
    pair.paste(cb, (0, 0)); pair.paste(ca, (cb.width + 8, 0)); pair.save(os.path.join(OUT, name + "_before_after.png")); panels.append(pair)
W = max(p.width for p in panels); H = sum(p.height + 6 for p in panels)
sheet = Image.new("RGB", (W, H), (40, 40, 40)); y = 0
for p in panels: sheet.paste(p, (0, y)); y += p.height + 6
sheet.save(os.path.join(OUT, "contact_sheet.png"))
for k in ("southampton_town_quay",):
    for tag, rooms in (("before", before), ("after", after)):
        caption(draw_room(rooms[k], QUAY, quay_sheet, 8), "%s %s: OSM Town Quay, Southampton (c) OpenStreetMap contributors ODbL" % (tag.upper(), k), 1).save(os.path.join(OUT, "overview_%s.png" % tag))
print("rendered", len(shots), "pairs, contact sheet and overviews")
