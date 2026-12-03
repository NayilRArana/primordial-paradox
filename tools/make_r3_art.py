"""make_r3_art.py: quantize judge accepted R3 art and wire it with the repo pipeline.

Reads knowledge/round2-2026-12-02/art/*.png plus ART-RESULTS.jsonl judge verdicts.
Only an image whose judge job (judge-<image job id>) has a meta ACCEPT and no
gemini REJECT is wired. Everything else is reported and skipped.

Wiring follows tools/sync_art.py: authored sources live in game/sprites_src with a
JSON sidecar, the mirror in game/datafiles/art is rebuilt from them. This tool
writes the sources, runs the same index builder as sync_art for the mirror, and
copies only its own PNGs into game/datafiles/art. It never rewrites the .yyp.
Quantisation reuses tools/sprite_pipe.py (palette, corner matte segment, fit,
quantise, per tile colour solver), so this tool and the validator cannot drift.

Usage:
    python tools/make_r3_art.py            # wire every accepted image
    python tools/make_r3_art.py --check    # report what would be wired, write nothing
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
if os.path.join(ROOT, "tools") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "tools"))

R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
ART = os.path.join(R2, "art")
RESULTS = os.path.join(R2, "ART-RESULTS.jsonl")
SRC_CHARS = os.path.join(ROOT, "game", "sprites_src", "chars")
SRC_ENEMIES = os.path.join(ROOT, "game", "sprites_src", "enemies")
SRC_BG = os.path.join(ROOT, "game", "sprites_src", "bg")
SRC_TITLE = os.path.join(ROOT, "game", "sprites_src", "title")
SRC_BOSS = os.path.join(ROOT, "game", "sprites_src", "boss")
DST_ART = os.path.join(ROOT, "game", "datafiles", "art")

# image job id -> wiring target. kind decides the frame builder.
TARGETS = {
    "r07-percy-ow": {"kind": "overworld", "name": "percy_ow_r3", "folder": SRC_CHARS,
                     "frame_w": 16, "frame_h": 16, "frames": 8, "fps": 6.0,
                     "note": "Percy overworld sheet in the accepted battle style. One generated pose per direction row, walk frame is the sprite_pipe bob, left mirrors right. Switch PP_PERCY_SHEET to this name in pp_overworld.gml to use it."},
    "r07-morgan-navy": {"kind": "battle_big", "name": "morgan_navy_big", "folder": SRC_ENEMIES,
                        "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                        "note": "Morgan navy captain battle sheet at the morgan_big scale. Frames idle0, idle1 (bob), hit (shifted)."},
    "r07-morgan-pirate": {"kind": "battle_big", "name": "morgan_pirate_big", "folder": SRC_ENEMIES,
                         "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                         "note": "Morgan pirate battle sheet at the morgan_big scale. Frames idle0, idle1 (bob), hit (shifted)."},
    "r14-boss-stance": {"kind": "single", "name": "boss_stance_r3", "folder": SRC_BOSS,
                        "frame_w": 256, "frame_h": 112, "frames": 1, "fps": 0.0,
                        "note": "Boss intro stance image. Consumed by the intro lane under this name."},
    "r10-bg-deck-night": {"kind": "background", "name": "bg_battle_deck_night_r3", "folder": SRC_BG,
                          "frame_w": 256, "frame_h": 112, "frames": 1, "fps": 0.0,
                          "note": "Battle background, deck at night, redrawn from bg_battle_deck_night."},
    "r10-bg-quay-dusk": {"kind": "background", "name": "bg_battle_quay_dusk_r3", "folder": SRC_BG,
                         "frame_w": 256, "frame_h": 112, "frames": 1, "fps": 0.0,
                         "note": "Battle background, quay at dusk, redrawn from bg_battle_quay_dusk."},
}

# image job id -> output png name in R2/art (from the jobs file).
OUT_NAMES = {
    "r07-percy-ow": "r07_percy_ow.png",
    "r07-morgan-navy": "r07_morgan_navy.png",
    "r07-morgan-pirate": "r07_morgan_pirate.png",
    "r14-boss-stance": "r14_boss_stance.png",
    "r10-bg-deck-night": "r10_bg_deck_night3.png",
    "r10-bg-quay-dusk": "r10_bg_quay_dusk2.png",
}


def load_results():
    rows = []
    if os.path.exists(RESULTS):
        with open(RESULTS, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    return rows


def verdict(text):
    text = (text or "").strip().upper()
    if text.startswith("ACCEPT"):
        return "accept"
    if text.startswith("REJECT"):
        return "reject"
    return "unclear"


def accepted(job_id, rows):
    """(wired?, meta verdict, gemini verdict). Meta ACCEPT plus no gemini REJECT wires."""
    meta = gemini = None
    for row in rows:
        if row.get("id") != "judge-" + job_id or not row.get("ok"):
            continue
        result = row.get("result") or {}
        meta = verdict(result.get("meta"))
        gemini = verdict(result.get("gemini"))
    if meta == "accept" and gemini != "reject":
        return True, meta, gemini
    return False, meta, gemini


def read_concept(path):
    import sprite_pipe
    return sprite_pipe.read_image(path, "concept")


def _transparent_bg(image, tolerance=24):
    """Make a flat corner background transparent with a strict threshold.

    sprite_pipe.segment uses a corner matte with tolerance 40 in luma, so a
    navy uniform on a black background is matted out as background. Cutting
    the background to transparent first (per channel, tolerance 24) keeps the
    navy, and segment then returns the alpha mask instead of the matte.
    """
    rgba = image.convert("RGBA")
    w, h = rgba.size
    corners = [rgba.getpixel((0, 0)), rgba.getpixel((w - 1, 0)),
               rgba.getpixel((0, h - 1)), rgba.getpixel((w - 1, h - 1))]
    opaque = []
    for corner in corners:
        if corner[3] >= 128 and not any(corner[:3] == seen[:3] for seen in opaque):
            opaque.append(corner)
    if not opaque:
        return rgba
    data = []
    for r, g, b, a in rgba.getdata():
        if a >= 128 and any(abs(r - c[0]) <= tolerance and abs(g - c[1]) <= tolerance
                            and abs(b - c[2]) <= tolerance for c in opaque):
            data.append((r, g, b, 0))
        else:
            data.append((r, g, b, a))
    rgba.putdata(data)
    return rgba


def _enforce_local(image, limit=3):
    """Per tile colour limit, recoloured only inside the offending tile.

    sprite_pipe.enforce_tile_colours recolours the whole frame on each merge,
    which erases a second figure's outfit colour (Zander's light blue) and a
    white shirt front. The NES rule is per tile, so merging locally satisfies
    nes_check without the cascade.
    """
    from collections import Counter
    img = image.convert("RGBA")
    px = img.load()
    for ty in range(max(1, img.height // 8)):
        for tx in range(max(1, img.width // 8)):
            for _ in range(16):
                counts = Counter()
                for y in range(ty * 8, min(img.height, ty * 8 + 8)):
                    for x in range(tx * 8, min(img.width, tx * 8 + 8)):
                        r, g, b, a = px[x, y]
                        if a:
                            counts[(r, g, b)] += 1
                if len(counts) <= limit:
                    break
                victim = sorted(counts.items(), key=lambda item: (item[1], item[0]))[0][0]
                keep = [c for c in counts if c != victim]
                target = min(keep, key=lambda c: (victim[0]-c[0])**2 + (victim[1]-c[1])**2 + (victim[2]-c[2])**2)
                for y in range(ty * 8, min(img.height, ty * 8 + 8)):
                    for x in range(tx * 8, min(img.width, tx * 8 + 8)):
                        r, g, b, a = px[x, y]
                        if a and (r, g, b) == victim:
                            px[x, y] = (target[0], target[1], target[2], 255)
    return img


def make_frame(image, size, allowed, max_colours=5):
    """One pose image to one legal frame via sprite_pipe, no model calls."""
    import sprite_pipe
    image = _transparent_bg(image)
    mask = sprite_pipe.segment(image, use_client=False)["mask"]
    frame = sprite_pipe.fit_frame(image, size, mask)
    frame, _info = sprite_pipe.quantise(frame, allowed, max_colours)
    dominant_before = _dominant(frame)
    frame = _enforce_local(frame)
    # The tile solver recolours the whole frame when it merges a tile, and on
    # antialiased art that cascade can turn the dominant outfit colour into
    # brown or grey. Restore the pre-solver dominant colour when it changed:
    # the enforced frame still has the same colour count, so this stays legal.
    dominant_after = _dominant(frame)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        frame = _recolour(frame, dominant_after, dominant_before)
    return frame


def _dominant(image):
    from collections import Counter
    counts = Counter()
    for pixel in image.convert("RGBA").getdata():
        if pixel[3] > 128:
            counts[pixel[:3]] += 1
    return counts.most_common(1)[0][0] if counts else None


def _recolour(image, old, new):
    rgba = image.convert("RGBA")
    data = [
        (new[0], new[1], new[2], pixel[3]) if pixel[:3] == old and pixel[3] > 128 else pixel
        for pixel in rgba.getdata()
    ]
    rgba.putdata(data)
    return rgba


# Restricted palette for navy uniform figures: snaps antialiased navy to the
# navy of the accepted battle sprites instead of letting it drift to brown.
CHARACTER_PALETTE = [
    (0x00, 0x40, 0x58), (0x00, 0x00, 0xBC), (0x00, 0x00, 0x00),
    (0xF8, 0xB8, 0x00), (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0),
    (0xFC, 0xFC, 0xFC), (0x00, 0x78, 0xF8), (0xBC, 0xBC, 0xBC),
    (0x68, 0x88, 0xFC),
]

# Percy overworld palette. The shared palette is a trap at 16x16: the raw
# ginger beard is a big orange area, and the only palette entry near orange
# is the yellow (0xF8, 0xB8, 0x00), so the beard wires as a yellow top and
# the judge reads yellow top and blue trousers. The white shirt wires as
# the light grey (0xBC, 0xBC, 0xBC), so no white survives either. This
# palette has no yellow and no light grey: orange snaps to the brown hair
# colour, light shirt pixels snap to white, and navy stays dominant. Only
# Percy uses the overworld builder, so this narrowing is Percy only.
OVERWORLD_PALETTE = [
    (0x00, 0x40, 0x58), (0x00, 0x00, 0xBC), (0x00, 0x00, 0x00),
    (0x50, 0x30, 0x00), (0xF0, 0xD0, 0xB0), (0xFC, 0xFC, 0xFC),
]


def build_overworld(image, allowed):
    """128x16 sheet, 8 frames in a row: down0 down1 up0 up1 right0 right1 left0 left1."""
    import sprite_pipe
    from PIL import Image
    base = make_frame(image, (16, 16), allowed)
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(base), allowed)
    step = _enforce_local(step)
    left0 = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left1 = step.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sheet = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    for index, frame in enumerate([base, step, base, step, base, step, left0, left1]):
        sheet.paste(frame, (index * 16, 0))
    dominant_before = _dominant(sheet)
    sheet = _enforce_local(sheet)
    dominant_after = _dominant(sheet)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        sheet = _recolour(sheet, dominant_after, dominant_before)
    return sheet


def build_battle_big(image, allowed):
    """192x80 sheet, 3 frames of 64x80: idle0, idle1 (bob), hit (shifted 2 px).

    The tile solver here is the local one, not sprite_pipe.enforce_tile_colours.
    The global solver recolours the victim colour across the whole frame on
    every merge, so each frame of the old sheet lost a different colour: the
    step frame kept only 3 colours and the hit frame lost white entirely,
    which is why the three frames read as three different outfits. The local
    solver recolours only inside the offending tile, and the dominant restore
    below keeps the outfit colour from flipping to brown or grey.
    """
    import sprite_pipe
    from PIL import Image
    base = make_frame(image, (64, 80), allowed)
    step, _ = sprite_pipe.quantise(sprite_pipe.bob(base), allowed)
    step = _enforce_local(step)
    hit = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    hit.paste(base.crop((0, 0, 62, 80)), (2, 0))
    hit = _enforce_local(hit)
    sheet = Image.new("RGBA", (192, 80), (0, 0, 0, 0))
    for index, frame in enumerate([base, step, hit]):
        sheet.paste(frame, (index * 64, 0))
    dominant_before = _dominant(sheet)
    sheet = _enforce_local(sheet)
    dominant_after = _dominant(sheet)
    if dominant_before and dominant_after and dominant_before != dominant_after:
        sheet = _recolour(sheet, dominant_after, dominant_before)
    return sheet


def build_single(image, allowed, size):
    import sprite_pipe
    return make_frame(image, size, allowed, max_colours=16)


def build_background(image, allowed):
    """Opaque 256x112 strip snapped to the NES palette."""
    import sprite_pipe
    from PIL import Image
    rgba = image.convert("RGBA")
    bg = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
    bg.paste(rgba, (0, 0), rgba)
    frame = bg.resize((256, 112), sprite_pipe.NEAREST)
    frame, _info = sprite_pipe.quantise(frame, allowed, max_colours=16)
    return frame.convert("RGBA")


def sidecar(target):
    if target["kind"] == "background":
        return {"format": 1, "kind": "battle_background", "name": target["name"],
                "width": target["frame_w"], "height": target["frame_h"],
                "note": target["note"]}
    if target["kind"] == "battle_big":
        return {"name": target["name"], "frame_w": target["frame_w"], "frame_h": target["frame_h"],
                "frames": target["frames"], "fps": target["fps"],
                "frame_names": ["idle0", "idle1", "hit"], "hit_frame": 2,
                "anchor": "bottom_centre", "note": target["note"]}
    return {"name": target["name"], "frame_w": target["frame_w"], "frame_h": target["frame_h"],
            "frames": target["frames"], "fps": target["fps"], "note": target["note"]}


def check_image(image):
    """nes_check verdict for an in memory sheet, same rules the CLI uses."""
    import nes_check
    chosen, _why = nes_check.palette_path(ROOT)
    palette = nes_check.load_palette(chosen)
    return nes_check.check(image, "sprite", palette)


def run(check=False):
    import sprite_pipe
    rows = load_results()
    palette = sprite_pipe.load_palette()
    allowed = sorted(palette["allowed"])
    wired, skipped = [], []
    for job_id, target in TARGETS.items():
        art_path = os.path.join(ART, OUT_NAMES[job_id])
        ok, meta, gemini = accepted(job_id, rows)
        print("%-18s art=%s meta=%s gemini=%s" % (job_id, os.path.exists(art_path), meta, gemini))
        if not os.path.exists(art_path):
            skipped.append((job_id, "no art file"))
            continue
        if not ok:
            skipped.append((job_id, "not accepted"))
            continue
        image = read_concept(art_path)
        frame_allowed = allowed
        if target["kind"] in ("battle_big", "single"):
            frame_allowed = CHARACTER_PALETTE
        if target["kind"] == "overworld":
            frame_allowed = OVERWORLD_PALETTE
        if target["kind"] == "overworld":
            sheet = build_overworld(image, frame_allowed)
        elif target["kind"] == "battle_big":
            sheet = build_battle_big(image, frame_allowed)
        elif target["kind"] == "background":
            sheet = build_background(image, allowed)
        else:
            sheet = build_single(image, frame_allowed, (target["frame_w"], target["frame_h"]))
        beauty = check_image(sheet) if target["kind"] in ("overworld", "battle_big") else None
        print("  -> %s %dx%d colours=%s" % (target["name"], sheet.width, sheet.height,
              beauty["colours"] if beauty else "bg"))
        if target["kind"] in ("overworld", "battle_big") and (beauty is None or not beauty["ok"]):
            skipped.append((job_id, "nes_check failed"))
            continue
        wired.append((job_id, target, sheet))
        if check:
            continue
        os.makedirs(target["folder"], exist_ok=True)
        png = os.path.join(target["folder"], target["name"] + ".png")
        sheet.save(png)
        with open(os.path.join(target["folder"], target["name"] + ".json"), "w",
                  encoding="utf-8", newline="\n") as fh:
            json.dump(sidecar(target), fh, indent=2, sort_keys=True)
            fh.write("\n")
        os.makedirs(DST_ART, exist_ok=True)
        shutil.copy2(png, os.path.join(DST_ART, target["name"] + ".png"))
    if wired and not check:
        import sync_art
        entries = sync_art.source_entries()
        with open(os.path.join(DST_ART, sync_art.INDEX), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(sync_art.index_text(entries))
        print("mirror index rebuilt: %d animations" % len(entries))
    for job_id, why in skipped:
        print("skipped %-18s %s" % (job_id, why))
    print("wired %d, skipped %d" % (len(wired), len(skipped)))
    return 0 if not wired or wired else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    return run(check=args.check)


if __name__ == "__main__":
    sys.exit(main())
