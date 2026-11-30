# ART-B-KNIFE-ICON 2026-11-01: the item knife, hand authored in the icons scene's own sprite row

Card `t_f5253687` (AUTO-SPRITE-NEXT). The queue row is `cand_r18_knife_icon` in
`data/sprite_redraw_queue.json`, "the knife icon, 16 x 16 cell". Nayil picked direction B, late NES polish, on
2026-10-26 19:00, and this cell follows it: bold outline, three tones, detailed tiles.

The cell is 16 x 16, the cell the row asks for. The art is `output/redraws/knife_icon_16.png`, one frame, drawn by
`tools/art/make_characters_v2.py --only-item-icon` from the hand written grid `KNIFE_ICON`. It is a candidate and
it is not in `game/`: see section 5.

## 1. Why this row, and not the two P1 rows

The queue's highest priority rows that are not done are `spr_title_konrad` and `spr_title_zander` (P1) and then
the three Percy crew rows (P2). All five are open on a gamedev question that a drawing cannot answer, and each one
carries its own Q in the row:

- Konrad and Zander sit behind the car's glass pane, which holds `$0C` on 103 px and `$20` on 14 px, and no entry
  of the title's four sprite palettes clears both (`knowledge/PALETTE-RULINGS-2026-10-25.md` section 2 and
  `knowledge/GATE-ART-R17-2026-10-26.md` section 2, "a redraw cannot fix either row").
- Percy and his three men read body `$12` and fail one pair on both grounds their rows name, `1.34:1` on the
  southampton paving and `2.95:1` on the style B preview paving against a 3.0 floor, which is the Q card
  `t_6a550bcf` posted.

So the next row down that a drawing can settle is the knife icon, and its own palettes argue for it: the icons
scene's `sp0` is `$0F $28 $30`, exactly the three entries the row's `palette_roles` name.

## 2. What was wrong

Measured, and it is the shipped art, not the candidate: `game/sprites_src/weapons/spr_pp_knife.png` is four frames,
the menu icon in frame 0 plus three slash frames, all drawn in Zander's hero triple `$0F $21 $31` (card PP-KNIFE,
`t_503707c8`).
The icons scene's four sprite rows are `sp0 $0F $28 $30`, `sp1 $0F $16 $30`, `sp2 $0F $1A $30` and
`sp3 $0F $12 $30` (`data/scene_palettes.json`), so `$21` and `$31` are in none of them:

    python tools/palette_synergy.py --scene icons --background output/knife_icon_menu_ground.png \
        --sprite game/sprites_src/weapons/spr_pp_knife.png --frame-w 16 --frame-h 16 --at 32,32
    FAIL, 8 failing pairs, two set_member per frame:
    sprite colour #3cbcfc ($21) is not in any of the scene's 4 sprite palettes
    sprite colour #a4e4fc ($31) is not in any of the scene's 4 sprite palettes

The sheet cannot be recoloured in place. One sheet is one sprite palette, and frames 1 to 3 are the swing drawn
over the battle strip, where the army blue is the right colour. So the icon is drawn as its own cell.

## 3. The drawing

Sixteen characters a row, codes `k` ink, `w` steel, `g` brass, `.` transparent, then one `Grid.outline()` pass so
no drawn pixel can reach the cell border without a line on it:

| part | rows | why |
|---|---|---|
| steel blade, spine on top, point at the upper right | 4 to 8 | the blade is the largest fill, which is what makes it the body the palette test reads |
| brass guard, two columns wide, taller than the blade | 3 to 9 | a guard that is shorter than the blade does not read as a guard at 1x |
| brass grip, five columns, with one ink rivet | 6 to 8 | the rivet is the only interior ink, so the grip is not a flat gold bar |
| outline, one pixel, from the pass | all | direction B's bold line, and it is what separates the icon from a navy panel |

The colour roles are measured, not liked. `tools/art/contrast_check.py` on the 2C02 luminances:

    $30 white on $02 navy    11.86:1
    $28 gold  on $02 navy     6.86:1
    $28 gold  on $30 white    1.73:1
    $30 white on $30 white    the white blob R3 refuses

So the body is the white blade and the gold is a detail: gold could not carry the shape on the menu paper, and
white costs nothing on the panel because the panel is dark.

## 4. The numbers as shipped

    knife_icon_16  3 colours #000000 #fcfcfc #f8b800  worst tile 3/3  drawn 91  ink 34 (37.4%)  orphans 0  leaks 0

| reading | value |
|---|---|
| colours | 3 (`$0F`, `$30`, `$28`), which is exactly icons `sp0` |
| worst 8x8 tile | 3 opaque colours of 3 |
| drawn pixels | 91, of which steel 34, brass 23, ink 34 (37.4 percent) |
| orphans | 0 |
| outline leaks | 0 |
| `nes_check.py --type sprite` | `16x16 4 tiles 3 colours PASS` |
| `palette_synergy.py` on the panel | `PASS, 1 sprite file(s), 0 failing pair(s)`, body `$30` row 3 on ground `$02` row 1 at 11.86:1, palettes that fit `[0]`, 4 inked tiles and 0 uncovered |
| `nes_audit_all.py --only knife` | `class asset 1 file(s), 1 pass, 0 fail`, exit 0 |

The ground is `output/knife_icon_menu_ground.png`, 256 x 240 of `$02 #0000bc`, built by
`output/_knife_icon_ground.py`. It is a probe, not an invention: `output/_icons_composite_1.json` records the
icons screen's top colour as `#0000bc` on 58490 of 61440 pixels, which is 95.2 percent, so the panel under an item
slot is one colour. The screen itself cannot be the ground, because palette_synergy then reports the demo screen's
own background areas (it spends more than four background palettes on purpose) and those failures would be
counted against the sprite.

## 5. What is not done, and whose it is

The icon is at `output/redraws/knife_icon_16.png` and it is not in `game/`. Promoting it means the weapons sheet
stops being one sprite palette, because its three slash frames are blue for the battle strip, and a sheet holds
one palette. Three ways out, and all three are gamedev's:

1. the item icon becomes its own sheet in icons `sp0`;
2. the icons scene's sprite row changes to Zander's triple;
3. the row stays a candidate and the shipped sheet stays as it is.

That is the Q written into the row and into the card.

## 6. The contact sheet

`python tools/art/make_characters_v2.py` now writes the item icons into `output/sprites_v2_sheet.png` as their own
labelled band, `KNIFE ICON`, under the five cast bands. The sheet is 640 x 992, six bands at 4x. Rebuild it with
one command; nothing in `game/` moves, because the icon's output path is `output/redraws/`.

Note for the next lane: this sheet used to be written with seven bands, the five cast plus the window and the
bubble, by `tools/art/make_title_rows_v2.py`. The audit row for the sheet is `by_product: true` and advisory
(`data/scene_palettes.json`), because two generators write different content under the one name. A run of
`make_title_rows_v2.py` will put the window and the bubble back and drop the knife band.

## 7. Checks run

- `python output/_knife_icon_ground.py`: panel ground written, one colour, 95.2 percent of the icons screen.
- `python tools/art/make_characters_v2.py --only-item-icon`: the readings in section 4.
- `python tools/palette_synergy.py --scene icons ...` on the shipped sheet and on the new cell: FAIL 8 pairs, then
  PASS 0 pairs.
- `python tools/nes_check.py output/redraws/knife_icon_16.png --type sprite`: PASS.
- `python tools/nes_audit_all.py --only knife`: 1 file, 1 pass, 0 fail, exit 0.
- `python -m pytest tests/test_make_characters_v2.py -q`: 12 passed.
- `python -m pytest tests -q -k "queue or dash"`: no row of the queue carries a long dash.

No game window was opened, no other game's art was read, and no key or login file was opened for this card.
