"""Stage 3, sprites: make the small sprite, quantise it and find the eyes.

Input: concept.json plus colored.png and parts.png beside it. Output:
sprite.png, sprite_parts.png, sprite_sheet.png ('sprite x8' and 'silhouette')
and sprite.json.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from . import common

CANVAS = 448
LINE_WEIGHTS = [("thin", 0.45), ("medium", 0.30), ("bold", 0.18)]
WEIGHT_ORDER = {"medium": 0, "thin": 1, "bold": 2}


class SpritesError(Exception):
    pass


def _resize_mask(mask, target_w, target_h):
    image = Image.fromarray((mask.astype(np.uint8) * 255), "L")
    image = image.resize((max(1, target_w), max(1, target_h)), Image.BOX)
    return np.asarray(image, dtype=np.float32) / 255.0


def _place(crop_cov, size, x_off, y_off):
    canvas = np.zeros((size, size), dtype=np.float32)
    h, w = crop_cov.shape
    canvas[y_off:y_off + h, x_off:x_off + w] = crop_cov
    return canvas


def _quantise(colour_numbers, palette):
    """Two sets of black and two colours, every 8 by 8 tile on one of them.

    Returns (new colour numbers, the two sets, the tile offset).
    """
    size = colour_numbers.shape[0]
    palette_rgb = np.array([common.hex_rgb(c) for c in palette], dtype=np.float64)
    dist = np.zeros((5, 5), dtype=np.float64)
    for a in range(5):
        for b in range(5):
            dist[a, b] = np.abs(palette_rgb[a] - palette_rgb[b]).sum()
    usable = colour_numbers >= 0
    values = np.clip(colour_numbers, 0, 4).astype(np.int64)

    pair_list = [(a, b) for a in range(1, 5) for b in range(a + 1, 5)]
    pixel_cost = np.zeros((len(pair_list), size, size), dtype=np.float64)
    for index, (a, b) in enumerate(pair_list):
        allowed = [0, a, b]
        pixel_cost[index] = np.minimum.reduce([dist[values, c] for c in allowed])
    pixel_cost[:, ~usable] = 0.0

    ys = np.arange(size)
    xs = np.arange(size)
    best = None
    for oy in range(8):
        for ox in range(8):
            ty = (ys + oy) // 8
            tx = (xs + ox) // 8
            ty = ty - ty.min()
            tx = tx - tx.min()
            nty = int(ty.max()) + 1
            ntx = int(tx.max()) + 1
            tile = np.add.outer(ty * ntx, tx).ravel()
            ntiles = nty * ntx
            tile_cost = np.zeros((len(pair_list), ntiles), dtype=np.float64)
            for index in range(len(pair_list)):
                tile_cost[index] = np.bincount(tile, weights=pixel_cost[index].ravel(),
                                               minlength=ntiles)
            for i in range(len(pair_list)):
                for j in range(i + 1, len(pair_list)):
                    total = float(np.minimum(tile_cost[i], tile_cost[j]).sum())
                    if best is None or total < best[0] - 1e-9:
                        best = (total, ox, oy, i, j, tile_cost, tile, ntiles)
    total, ox, oy, i, j, tile_cost, tile, ntiles = best
    chosen_sets = (pair_list[i], pair_list[j])
    which = (tile_cost[j] < tile_cost[i])[tile].reshape(size, size)
    new = colour_numbers.copy()
    for tile_set, selector in ((chosen_sets[0], ~which), (chosen_sets[1], which)):
        mask = usable & selector
        allowed = [0, tile_set[0], tile_set[1]]
        for c in range(5):
            pick = min(allowed, key=lambda k: (dist[c, k], k))
            new[mask & (values == c)] = pick
    return new, chosen_sets, (ox, oy)


def _build(colour_numbers, palette, paper):
    rgba = np.zeros(colour_numbers.shape + (4,), dtype=np.uint8)
    for number, colour in enumerate(palette):
        r, g, b = common.hex_rgb(colour)
        mask = colour_numbers == number
        rgba[mask] = (r, g, b, 255)
    return Image.fromarray(rgba, "RGBA")


def _frame_layers(parts, size):
    """Per pixel: area id (0 when none) for the covered areas."""
    out = np.zeros((size, size), dtype=np.int32)
    for region_id in range(1, 256):
        mask = parts == region_id
        if not mask.any():
            continue
        out[mask] = region_id
    return out


def run(input_path, out_dir, seed=0, size=48):
    input_path = Path(input_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not input_path.exists():
        raise SpritesError("input not found: %s" % input_path)
    size = common.parse_size(size)
    concept_path = input_path
    concept = common.read_json(concept_path)
    base = concept_path.parent
    colored_path = base / "colored.png"
    parts_path = base / "parts.png"
    if not colored_path.exists() or not parts_path.exists():
        raise SpritesError("colored.png and parts.png must sit beside %s" % concept_path)
    coloured = Image.open(colored_path).convert("RGBA")
    parts_img = Image.open(parts_path).convert("L")
    coloured_arr = np.asarray(coloured)
    parts_arr = np.asarray(parts_img)
    if parts_arr.shape != (CANVAS, CANVAS):
        raise SpritesError("parts.png must be 448 by 448")
    silhouette = coloured_arr[:, :, 3] > 0
    ink = parts_arr == 255
    if not silhouette.any():
        raise SpritesError("colored.png is empty")
    palette = list(concept["colours"])  # black first, then 1..4
    palette = ["000000"] + [c.lstrip("#") for c in palette[1:5]]
    region_colour = {int(r["id"]): int(r["colour"]) for r in concept["regions"]}
    area_ids = sorted(region_colour)

    box = common.area_box(silhouette)
    bx0, by0, bx1, by1 = box
    bw = bx1 - bx0
    bh = by1 - by0
    limit = size - 2
    scale = min(limit / float(max(1, bw)), limit / float(max(1, bh)))
    tw = max(1, int(round(bw * scale)))
    th = max(1, int(round(bh * scale)))
    x_off = (size - tw) // 2
    y_off = (size - 1) - th  # bottom row size - 2, one pixel border all round

    def resample(mask):
        crop = mask[by0:by1, bx0:bx1]
        return _place(_resize_mask(crop, tw, th), size, x_off, y_off)

    silhouette_cov = resample(silhouette)
    ink_cov = resample(ink)
    cover = {area_id: resample(parts_arr == area_id) for area_id in area_ids}
    if cover:
        stack = np.stack([cover[a] for a in area_ids], axis=0)
        best_index = np.argmax(stack, axis=0)
        best_cover = np.max(stack, axis=0)
    else:
        stack = np.zeros((1, size, size), dtype=np.float32)
        best_index = np.zeros((size, size), dtype=np.int32)
        best_cover = np.zeros((size, size), dtype=np.float32)
    best_colour = np.zeros((size, size), dtype=np.int32)
    for index, area_id in enumerate(area_ids):
        best_colour[best_index == index] = region_colour[area_id]
    best_colour[best_cover <= 0] = 0
    area_at = np.zeros((size, size), dtype=np.int32)
    for index, area_id in enumerate(area_ids):
        area_at[(best_index == index) & (best_cover > 0)] = area_id

    # eyes from the first mirrored blob pair in the concept boxes, scaled and
    # rounded, at least 2 by 2
    eye_boxes = []
    for pair in list(concept.get("eyes", []))[:1]:
        boxes = []
        for box448 in pair:
            x0 = int(round((box448[0] - bx0) * scale + x_off))
            y0 = int(round((box448[1] - by0) * scale + y_off))
            x1 = int(round((box448[2] - bx0) * scale + x_off))
            y1 = int(round((box448[3] - by0) * scale + y_off))
            x0 = max(0, min(size - 1, x0))
            y0 = max(0, min(size - 1, y0))
            x1 = max(x0 + 2, min(size, x1))
            y1 = max(y0 + 2, min(size, y1))
            boxes.append([int(x0), int(y0), int(x1), int(y1)])
        # one width, height and top for both eyes
        width = int(round(sum(b[2] - b[0] for b in boxes) / 2.0))
        height = int(round(sum(b[3] - b[1] for b in boxes) / 2.0))
        top = min(b[1] for b in boxes)
        width = max(2, width)
        height = max(2, height)
        fixed = []
        for b in boxes:
            cx = (b[0] + b[2]) // 2
            x0 = max(0, min(size - width, cx - width // 2))
            y0 = max(0, min(size - height, top))
            fixed.append([x0, y0, x0 + width, y0 + height])
        eye_boxes.extend(fixed)

    lightest = max(range(1, 5), key=lambda i: (common.brightness(common.hex_rgb(palette[i])), -i))
    opaque = silhouette_cov > 0.45

    candidates = []
    for weight_name, threshold in LINE_WEIGHTS:
        arr = np.full((size, size), -1, dtype=np.int32)
        arr[opaque] = best_colour[opaque]
        black = opaque & ((ink_cov >= threshold) | (best_colour == 0))
        arr[opaque & ~black] = best_colour[opaque & ~black]
        arr[black] = 0
        # blacken every opaque pixel with a see through pixel beside it
        padded = np.pad(opaque, 1, constant_values=False)
        beside = ~(padded[0:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, 0:-2] & padded[1:-1, 2:])
        arr[opaque & beside] = 0
        # eyes
        for (x0, y0, x1, y1) in eye_boxes:
            w = x1 - x0
            h = y1 - y0
            cx = (x0 + x1 - 1) / 2.0
            cy = (y0 + y1 - 1) / 2.0
            for y in range(max(0, y0), min(size, y1)):
                for x in range(max(0, x0), min(size, x1)):
                    if ((x - cx) / max(1.0, w / 2.0)) ** 2 + ((y - cy) / max(1.0, h / 2.0)) ** 2 <= 1.15:
                        arr[y, x] = 0
            if w >= 3 and h >= 3:
                gx = min(size - 1, x0 + 1)
                gy = min(size - 1, y0 + 1)
                arr[gy, gx] = lightest
        quantised, sets, offset = _quantise(arr, palette)
        opaque_count = int(opaque.sum())
        coloured = {int(c): 0 for c in range(1, 5)}
        for value in quantised[opaque].tolist():
            if value in coloured:
                coloured[value] += 1
        lost = 0
        for area_id in area_ids:
            colour = region_colour[area_id]
            if (opaque & (area_at == area_id)).any() and coloured.get(colour, 0) == 0:
                lost += 1
        black_count = int((quantised == 0).sum())
        black_share = black_count / float(max(1, opaque_count))
        labels, pieces = common.label(quantised == 0)
        score = 2.0 * lost + 25.0 * max(0.0, black_share - 0.36) + 5.0 * max(0, pieces - 1)
        candidates.append({
            "name": weight_name, "threshold": threshold, "arr": quantised,
            "sets": sets, "offset": offset, "lost": lost, "pieces": pieces,
            "black_share": black_share, "score": score, "area_at": area_at.copy(),
        })

    # the seed turns the order when two line weights measure the same
    candidates.sort(key=lambda c: (round(c["score"], 6),
                                   (WEIGHT_ORDER[c["name"]] - int(seed)) % len(LINE_WEIGHTS)))
    chosen = candidates[0]

    sprite_img = _build(chosen["arr"], palette, "fce0a8")
    sprite_path = out_dir / "sprite.png"
    common.save_png(sprite_img, sprite_path)

    # sprite_parts: 0 see through, 255 ink, area numbers elsewhere
    sprite_parts = np.zeros((size, size), dtype=np.uint8)
    opaque_px = chosen["arr"] >= 0
    sprite_parts[opaque_px] = 255
    coloured_px = opaque_px & (chosen["arr"] > 0)
    sprite_parts[coloured_px] = np.clip(chosen["area_at"][coloured_px], 0, 254)
    sprite_parts_path = out_dir / "sprite_parts.png"
    common.save_png(Image.fromarray(sprite_parts, "L"), sprite_parts_path)

    silhouette_rgba = np.zeros((size, size, 4), dtype=np.uint8)
    silhouette_rgba[opaque_px] = (0, 0, 0, 255)
    sheet_img = common.sheet(
        [sprite_img, Image.fromarray(silhouette_rgba, "RGBA")],
        ["sprite x8", "silhouette"], 8)
    sheet_path = out_dir / "sprite_sheet.png"
    common.save_png(sheet_img, sheet_path)

    # swinging part: the biggest area far out to one side
    mid = size / 2.0
    swing_id = "none"
    swing_side = 1
    best_swing = None
    for area_id in area_ids:
        mask = (chosen["arr"] > 0) & (chosen["area_at"] == area_id)
        if not mask.any():
            continue
        ys, xs = np.nonzero(mask)
        mean_x = float(xs.mean())
        if abs(mean_x - mid) <= 0.20 * size:
            continue
        # grow one pixel into the lines, never by colour
        grown = common.grow(mask, 1) & ((chosen["arr"] == 0) | mask)
        pieces_mask = common.label(grown)[0]
        best_piece_area = 0
        for piece in range(1, int(pieces_mask.max()) + 1):
            count = int((pieces_mask == piece).sum())
            if count > best_piece_area:
                best_piece_area = count
        if best_piece_area > 8 and (best_swing is None or best_piece_area > best_swing[0]):
            best_swing = (best_piece_area, area_id, 1 if mean_x > mid else -1)
    if best_swing is not None:
        swing_id = int(best_swing[1])
        swing_side = int(best_swing[2])

    eye_bottom = max((b[3] for b in eye_boxes), default=0)
    cut_row = eye_bottom + 2 if eye_boxes else int(round(0.6 * size))
    cut_row = max(1, min(size - 6, cut_row))

    report = {
        "stage": "sprites",
        "size": int(size),
        "seed": int(seed),
        "colours": palette,
        "sets": [list(s) for s in chosen["sets"]],
        "tile_offset": list(chosen["offset"]),
        "eyes": eye_boxes,
        "eyes_found": bool(eye_boxes),
        "line_weight": chosen["name"],
        "line_threshold": chosen["threshold"],
        "lost_areas": int(chosen["lost"]),
        "pieces": int(chosen["pieces"]),
        "black_share": round(float(chosen["black_share"]), 4),
        "score": round(float(chosen["score"]), 4),
        "swinging_part": swing_id,
        "swing_side": swing_side,
        "cut_row": int(cut_row),
        "foot": [size // 2, size],
        "frame_side": size + 16,
        "scale": round(float(scale), 6),
        "bbox": [bx0, by0, bx1, by1],
        "parts": {str(k): int(v) for k, v in region_colour.items()},
        "candidates": [
            {"name": c["name"], "score": round(float(c["score"]), 4),
             "lost_areas": int(c["lost"]), "pieces": int(c["pieces"]),
             "black_share": round(float(c["black_share"]), 4)}
            for c in candidates
        ],
    }
    sprite_json = out_dir / "sprite.json"
    common.write_json(sprite_json, report)
    choices = [{
        "choice": "line_weight",
        "pick": chosen["name"],
        "command": "score %.2f with %d lost areas, %d ink pieces, black share %.3f" % (
            chosen["score"], chosen["lost"], chosen["pieces"], chosen["black_share"]),
        "why": "least score; medium first on a tie",
        "options": [c["name"] for c in candidates],
    }]
    return {
        "inputs": [str(concept_path), str(colored_path), str(parts_path)],
        "outputs": {
            "sprite.png": str(sprite_path), "sprite_parts.png": str(sprite_parts_path),
            "sprite_sheet.png": str(sheet_path), "sprite.json": str(sprite_json),
        },
        "choices": choices,
        "warnings": [],
    }
