# Characters with skin, hair and clothes inside the NES sprite rules (2026-12-01)

## Problem
Every walking sheet was one three colour sprite row, so skin, hair and clothes could not differ (Ember scored the cast 2 to 6 out of 10).
The PPU gives each hardware sprite one of four sprite palettes of three colours plus transparency, and a scene has only four rows.

## Options reviewed (Ember 3 votes, Gemini asked but answered 429 on every retry)
- A. A second 8x8 sprite overlaid on every tile with another palette: doubles OAM cost, 8 per scanline breaks with a party of three.
- B. Split by 8x8 tile: head tiles (rows 0 to 7) use ONE shared head row {black, skin, white}, body tiles (rows 8 to 15) use the hero's own body row. No extra sprites.
- C. One face detail sprite per character: +1 to 2 sprites each, still one skin colour per row.
- D. Four colours in one row: not hardware, rejected.
Votes: B, B, B. Risk named by all three: only 3 body rows are left, so Percy, Zander and the sailor share the navy body row.

## Decision: B, the walking cast is drawn as 8x8 hardware sprites
Precedent: tools/art/scene_palette.py CAST_SPRITES already judges the title cast per 8x8 tile ("each tile may pick its own one of the four sprite
palettes"). The walking sheets join that ruling. Four rows per walking scene (ship, southampton, westminster, winchester):
head row $0F $36 $30 (black, skin #f0d0b0, white); navy body $0F $12 $30 (zander, percy, sailor); orange body $0F $17 $28 (konrad); grey body $00 $0F $30 (hadrian, uriel).
Outlines are black everywhere (they were navy or brown), hair is black or white, skin is $36, hands are body colour or ink.

## Exact rule changes (every file has a .bak-20261201-charart3 beside it)
- tools/char_split_palette_20261201.py (new): recolours each sheet by role; wired into tools/art/make_characters_v2.py image_of (by cast name) and art/make_uriel_ow.py so generators reproduce the sheets.
- data/palettes/scene_ship.json, scene_southampton.json, scene_westminster.json, scene_winchester.json: the four sprite rows above (towns keep the order grey, orange, head, navy; the ship keeps grey, navy, head, orange).
- data/scene_palettes.json: regenerated with tools/scene_palette_set.py build --write.
- tools/check_scene_palettes.py: WALK_SPRITE_HEIGHT = 8, the ship's walking cast is grouped 8x8 instead of 8x16 (title sprites stay 8x16).
- tools/art/scene_palette.py cast_profiles: the walking cast is read as 8x8 groups.
- tools/palette_synergy.py: WALKING_CAST sheets are judged per 8x8 tile (R6), not as one whole 16x16 frame.
- tests/test_scene_palette_set.py: the party rows, WALKING_ROWS, SHEET_TRIPLES (body tiles) and a head row assertion are the new design.
- tools/nes_check.py, nes_composite_check.py, check_runtime_palette.py, check_palette_recipes.py: unchanged (already 8x8 per tile, 2C02 palette, 3 colours per tile).
- Not changed on purpose: GML (sprites are drawn untinted from the PNGs, so no runtime table moves), the battle sheets, the title cast, the environment palettes.

## Also in this pass
Side walk stride (tools/polish_ow_stride_20261201.py), mouth pixels (polish_ow_faces_20261201.py), pedestrian palette snapped to the 2C02 (polish_ped_palette_20261201.py), and
art/make_pedestrians.py regenerates ped_ow_v1 (30 frames) with those fixes, byte for byte.
