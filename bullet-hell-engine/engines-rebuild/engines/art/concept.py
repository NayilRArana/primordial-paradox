"""Stage 2, concept: colour the closed areas in one of eight schemes.

Input: lines.png plus its lines.json. Output: colored.png, parts.png,
concept.png (the concept sheet of all eight schemes) and concept.json.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import common

CANVAS = 448
MIN_AREA = 24  # eye glints can be about 40 pixels; they must stay colour-able
MAX_AREAS = 255
SMALL_FILL = 600
BLOB_ACROSS = 160
DARK_BODY_COST = 16  # RUNBOOK: body colour brightness under 100 costs 16


class ConceptError(Exception):
    pass


def _region_table(labels, count, width):
    """Stats for every label: area, box, centre."""
    table = [None] * (count + 1)
    for number in range(1, count + 1):
        mask = labels == number
        box = common.area_box(mask)
        if box is None:
            continue
        ys, xs = np.nonzero(mask)
        table[number] = {
            "id": number,
            "area": int(mask.sum()),
            "box": [int(box[0]), int(box[1]), int(box[2]), int(box[3])],
            "centre": [float(xs.mean()), float(ys.mean())],
        }
    return table


def _inside(point, box, pad=0):
    return (box[0] - pad <= point[0] < box[2] + pad and box[1] - pad <= point[1] < box[3] + pad)


def _overlap(box_a, box_b):
    x0 = max(box_a[0], box_b[0])
    y0 = max(box_a[1], box_b[1])
    x1 = min(box_a[2], box_b[2])
    y1 = min(box_a[3], box_b[3])
    if x1 <= x0 or y1 <= y0:
        return 0
    return (x1 - x0) * (y1 - y0)


def _mirrored(a, b, axis):
    if a["area"] <= 0 or b["area"] <= 0:
        return False
    ratio = a["area"] / float(b["area"])
    if ratio < 0.6 or ratio > 1.67:
        return False
    ha = a["box"][3] - a["box"][1]
    hb = b["box"][3] - b["box"][1]
    if abs(ha - hb) > 24:
        return False
    if abs(a["centre"][1] - b["centre"][1]) > 24:
        return False
    midpoint = 0.5 * (a["centre"][0] + b["centre"][0])
    if abs(midpoint - axis) > 30:
        return False
    if abs(a["centre"][0] - b["centre"][0]) <= 30:
        return False
    return True


def _find_pairs(items, axis):
    """Mutual mirrored pairs. items is a list of dicts with id/area/box/centre."""
    best = {}
    for a in items:
        options = []
        for b in items:
            if a["id"] == b["id"]:
                continue
            if _mirrored(a, b, axis):
                ratio = max(a["area"] / float(b["area"]), b["area"] / float(a["area"]))
                options.append((ratio, abs(a["centre"][0] - b["centre"][0]), b["id"]))
        if options:
            options.sort()
            best[a["id"]] = options[0][2]
    pairs = []
    seen = set()
    for a_id, b_id in best.items():
        if best.get(b_id) == a_id and a_id not in seen and b_id not in seen:
            pairs.append((min(a_id, b_id), max(a_id, b_id)))
            seen.add(a_id)
            seen.add(b_id)
    return sorted(set(pairs))


def _neighbours(labels, shape, region, radius):
    x0, y0, x1, y1 = region["box"]
    h, w = shape
    y0 = max(0, y0 - radius - 1)
    x0 = max(0, x0 - radius - 1)
    y1 = min(h, y1 + radius + 1)
    x1 = min(w, x1 + radius + 1)
    area_id = region["id"]
    part = labels[y0:y1, x0:x1]
    mask = part == area_id
    grown = common.grow(mask, radius)
    found = set(int(v) for v in np.unique(part[grown]) if v != 0 and v != area_id)
    return found


def _paint(regions, neighbours, colours, pair_list, total_area):
    """Assign colour numbers 1..4 to the areas for one scheme."""
    palette = [(0, 0, 0)] + [common.hex_rgb(c) for c in colours]
    bright = [common.brightness(p) for p in palette]
    lighter = max(range(1, 5), key=lambda i: (bright[i], -i))
    usage = {1: 0, 2: 0, 3: 0, 4: 0}

    colour = {}

    highlights = [r for r in regions if r["highlight"]]
    for region in highlights:
        colour[region["id"]] = lighter
        usage[lighter] += 1

    rest = [r for r in regions if not r["highlight"]]
    if rest:
        largest = max(rest, key=lambda r: (r["area"], -r["id"]))
        colour[largest["id"]] = 1
        usage[1] += 1

    def conflicts(region, pick):
        """Neighbours already painted the same colour."""
        count = 0
        for other in neighbours[region["id"]]:
            if other in colour and colour[other] == pick:
                count += 1
        return count

    faces = [r for r in regions if r["face"] and not r["highlight"] and r["id"] not in colour]
    bright_choices = [i for i in range(1, 5) if bright[i] > 156] or [1, 2, 3, 4]
    for region in sorted(faces, key=lambda r: (-r["area"], r["id"])):
        pick = min(bright_choices, key=lambda i: (conflicts(region, i), usage[i], i))
        colour[region["id"]] = pick
        usage[pick] += 1

    pair_of = {}
    for a, b in pair_list:
        pair_of[a] = b
        pair_of[b] = a

    pending = [r for r in regions if r["id"] not in colour]
    pending.sort(key=lambda r: (r["centre"][1], r["centre"][0], r["id"]))
    for region in pending:
        if region["id"] in colour:
            continue
        mate = pair_of.get(region["id"])
        choices = [1, 2, 3, 4]
        if mate in colour:
            choices = [colour[mate]]
        pick = min(choices, key=lambda i: (conflicts(region, i), usage[i], i))
        if region["area"] > 0.12 * max(1, total_area) and not any(
                other in colour and colour[other] == 1 for other in neighbours[region["id"]]):
            pick = 1
        colour[region["id"]] = pick
        usage[pick] += 1
        if mate is not None and mate not in colour:
            colour[mate] = pick
            usage[pick] += 1

    # A pair always shares one colour.
    for a, b in pair_list:
        if colour.get(a) != colour.get(b):
            colour[b] = colour[a]

    cost = 0.0
    look_alike = 0
    for region in regions:
        if region["highlight"]:
            continue
        mine_index = colour[region["id"]]
        mine = palette[mine_index]
        for other in neighbours[region["id"]]:
            if other <= region["id"] or other not in colour:
                continue
            if regions[other - 1]["highlight"]:
                continue
            theirs = palette[colour[other]]
            diff = abs(bright[mine_index] - common.brightness(theirs))
            rgb_diff = sum(abs(mine[k] - theirs[k]) for k in range(3))
            if diff < 30 and rgb_diff < 200:
                look_alike += 1
    cost += look_alike
    if rest:
        body = max(rest, key=lambda r: r["area"])
        if common.brightness(palette[colour[body["id"]]]) < 100:
            cost += DARK_BODY_COST
    return colour, cost


def run(input_path, out_dir, seed=0, size=48):
    input_path = Path(input_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not input_path.exists():
        raise ConceptError("input not found: %s" % input_path)
    try:
        image = Image.open(input_path)
        image.load()
    except Exception as exc:
        raise ConceptError("cannot open %s: %s" % (input_path, exc)) from exc
    if image.mode not in ("L", "RGB", "RGBA"):
        image = image.convert("L")
    grey = np.asarray(image.convert("L"), dtype=np.uint8)
    if grey.shape != (CANVAS, CANVAS):
        raise ConceptError("lines.png must be %d by %d, got %d by %d" % (CANVAS, CANVAS, grey.shape[1], grey.shape[0]))
    ink = grey < 128
    if not ink.any():
        raise ConceptError("no ink in %s" % input_path)

    sidecar = input_path.with_suffix(".json")
    meta = {}
    if sidecar.exists():
        meta = common.read_json(sidecar)
    width = float(meta.get("line_width", 0) or 0)
    width_source = "lines.json"
    if width <= 0:
        skeleton = common.thin(ink)
        width = float(ink.sum()) / max(1.0, float(skeleton.sum()))
        width = float(min(max(width, 2.0), 16.0))
        width_source = "estimated"

    labels, count = common.label(~ink)
    border = set(np.unique(np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]])).tolist())
    raw = []
    for number in range(1, count + 1):
        if number in border:
            continue
        area = int((labels == number).sum())
        if area < MIN_AREA:
            continue
        raw.append((number, area))
    if len(raw) > MAX_AREAS:
        raise ConceptError("over %d areas (%d close); simplify the drawing" % (MAX_AREAS, len(raw)))
    # renumber the closed areas 1..N in reading order
    renumber = {}
    clean = np.zeros_like(labels, dtype=np.uint8)
    idx = 0
    for number, _area in raw:
        idx += 1
        renumber[number] = idx
        clean[labels == number] = idx
    labels = clean.astype(np.int32)
    count = idx
    if count == 0:
        raise ConceptError("no closed areas found; close the outline")

    table = _region_table(labels, count, width)
    regions = []
    for number in range(1, count + 1):
        entry = table[number]
        if entry is None:
            continue
        regions.append(entry)

    biggest = max(regions, key=lambda r: (r["area"], -r["id"]))
    axis = 0.5 * (biggest["box"][0] + biggest["box"][2])

    # solid shapes (blobs): fill areas under SMALL_FILL, then close and open
    # by the line width. Every small hole in the ink counts, not only the
    # areas big enough to colour.
    hole_labels, hole_count = common.label(~ink)
    hole_areas = np.bincount(hole_labels.ravel(), minlength=hole_count + 1)
    hole_border = set(np.unique(np.concatenate([
        hole_labels[0, :], hole_labels[-1, :], hole_labels[:, 0], hole_labels[:, -1]])).tolist())
    small = np.zeros_like(ink)
    for number in range(1, hole_count + 1):
        if number not in hole_border and hole_areas[number] < SMALL_FILL:
            small |= hole_labels == number
    filled = ink | small
    k = int(width // 2) + 3
    solid = common.grow(common.shrink(filled, k), k)
    blob_labels, blob_count = common.label(solid)
    blobs = []
    blob_table = _region_table(blob_labels, blob_count, width)
    for number in range(1, blob_count + 1):
        entry = blob_table[number]
        if entry is None:
            continue
        bw = entry["box"][2] - entry["box"][0]
        bh = entry["box"][3] - entry["box"][1]
        if bw > BLOB_ACROSS or bh > BLOB_ACROSS:
            continue
        fill = entry["area"] / float(max(1, bw * bh))
        if fill <= 0.55:
            continue
        entry["fill"] = round(fill, 3)
        blobs.append(entry)

    for region in regions:
        region["highlight"] = bool(region["area"] < 66 and any(
            _inside(region["centre"], blob["box"]) for blob in blobs))
        region["pair"] = None
        region["face"] = False

    region_pairs = _find_pairs(regions, axis)
    for a, b in region_pairs:
        regions[a - 1]["pair"] = b
        regions[b - 1]["pair"] = a

    blob_pairs = _find_pairs(blobs, axis)
    for a, b in blob_pairs:
        for blob in blobs:
            if blob["id"] == a:
                blob["pair"] = b
            elif blob["id"] == b:
                blob["pair"] = a
    for blob in blobs:
        blob.setdefault("pair", None)

    for region in regions:
        if region["highlight"]:
            continue
        for blob in blobs:
            if blob.get("pair") is None:
                continue
            box = [blob["box"][0] - 8, blob["box"][1] - 8, blob["box"][2] + 8, blob["box"][3] + 8]
            inside = int((labels == region["id"])[max(0, box[1]):box[3], max(0, box[0]):box[2]].sum())
            if inside > 100:
                region["face"] = True
                break

    radius = int(width) + 3
    neighbours = {region["id"]: _neighbours(labels, labels.shape, region, radius) for region in regions}

    # eyes: mirrored blob pairs, upper part, blob pairs first then biggest
    eyes = []
    for a, b in blob_pairs:
        ba = next(x for x in blobs if x["id"] == a)
        bb = next(x for x in blobs if x["id"] == b)
        if ba["centre"][1] < 0.75 * CANVAS and bb["centre"][1] < 0.75 * CANVAS:
            eyes.append([ba["box"], bb["box"]])
    eyes.sort(key=lambda pair: (min(pair[0][1], pair[1][1]), -abs(pair[0][2] - pair[0][0])))

    # try all eight schemes, free answer: least cost, list order turned by seed
    results = []
    total_area = sum(r["area"] for r in regions)
    for index, (name, colours) in enumerate(common.SCHEMES):
        colour_map, cost = _paint(regions, neighbours, colours, region_pairs, total_area)
        results.append((index, name, colours, colour_map, cost))
    best_cost = min(r[4] for r in results)
    tied = [r for r in results if r[4] == best_cost]
    chosen = min(tied, key=lambda r: (r[0] - seed) % len(common.SCHEMES))
    index, scheme_name, colours, colour_map, cost = chosen

    palette = [(0, 0, 0)] + [common.hex_rgb(c) for c in colours]
    rgba = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    rgba[ink] = (0, 0, 0, 255)
    parts = np.zeros((CANVAS, CANVAS), dtype=np.uint8)
    parts[ink] = 255
    for region in regions:
        pick = colour_map[region["id"]]
        mask = labels == region["id"]
        rgba[mask] = palette[pick] + (255,)
        parts[mask] = region["id"]
        region["colour"] = pick
        region["colour_hex"] = colours[pick - 1]
    colored = Image.fromarray(rgba, "RGBA")
    colored_path = out_dir / "colored.png"
    common.save_png(colored, colored_path)

    parts_path = out_dir / "parts.png"
    common.save_png(Image.fromarray(parts, "L"), parts_path)

    # concept sheet: all eight schemes on a 766 by 480 board
    board = Image.new("RGB", (766, 480), "#fce0a8")
    draw = ImageDraw.Draw(board)
    font = common._default_font()
    for i, (name, scheme_colours, scheme_map, scheme_cost) in enumerate(
            [(r[1], r[2], r[3], r[4]) for r in results]):
        grid = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
        grid[ink] = (0, 0, 0, 255)
        pal = [(0, 0, 0)] + [common.hex_rgb(c) for c in scheme_colours]
        for region in regions:
            grid[labels == region["id"]] = pal[scheme_map[region["id"]]] + (255,)
        picture = common.composite_rgba(Image.fromarray(grid, "RGBA"), (252, 224, 168))
        picture = picture.resize((176, 176), Image.NEAREST)
        col = i % 4
        row = i // 4
        x = 10 + col * 189
        y = 10 + row * 234
        board.paste(picture, (x, y))
        if name == scheme_name:
            draw.rectangle([x - 2, y - 2, x + 177, y + 177], outline=(0, 0, 0), width=2)
        if font is not None:
            draw.text((x, y + 180), "%s %s" % (name, "chosen" if name == scheme_name else ""),
                      fill=(0, 0, 0), font=font)
    concept_path = out_dir / "concept.png"
    common.save_png(board, concept_path)

    report = {
        "stage": "concept",
        "size": CANVAS,
        "seed": int(seed),
        "scheme": scheme_name,
        "scheme_index": int(index),
        "colours": [common.BLACK] + [str(c) for c in colours],
        "cost": float(cost),
        "costs": {r[1]: float(r[4]) for r in results},
        "tied_schemes": tied,
        "pairs": [[int(a), int(b)] for a, b in region_pairs],
        "line_width": round(float(width), 2),
        "line_width_source": width_source,
        "axis": axis,
        "areas": len(regions),
        "regions": [
            {
                "id": r["id"], "area": r["area"], "box": r["box"],
                "centre": [round(r["centre"][0], 2), round(r["centre"][1], 2)],
                "highlight": r["highlight"], "pair": r["pair"], "face": r["face"],
                "colour": r["colour"], "colour_hex": r["colour_hex"],
                "neighbours": sorted(neighbours[r["id"]]),
            } for r in regions
        ],
        "blobs": [
            {"id": b["id"], "area": b["area"], "box": b["box"],
             "centre": [round(b["centre"][0], 2), round(b["centre"][1], 2)],
             "fill": b["fill"], "pair": b["pair"]} for b in blobs
        ],
        "eyes": eyes,
    }
    concept_json = out_dir / "concept.json"
    common.write_json(concept_json, report)
    choices = [{
        "choice": "scheme",
        "pick": scheme_name,
        "command": "least look alike neighbour pairs (%d); body brightness gate" % int(cost),
        "why": "fewest look alike neighbours; seed turns a tie",
        "options": [r[1] for r in results if r[4] == best_cost],
    }]
    return {
        "inputs": [str(input_path), str(sidecar)] if sidecar.exists() else [str(input_path)],
        "outputs": {
            "colored.png": str(colored_path), "parts.png": str(parts_path),
            "concept.png": str(concept_path), "concept.json": str(concept_json),
        },
        "choices": choices,
        "warnings": [],
    }
