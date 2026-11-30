# SPRITE-ROUND 2026-11-15, card t_88ef0b76: the party frame on the palette the ui scene carries today

Written by the assistant profile on 2026-11-15 Pacific. One row, one drawing, one measured defect
closed in the scratch folder the row's owner tool does not hold.

## 1. Why this row, when no row was open

`data/sprite_redraw_queue.json` holds 59 entries today: 48 `done`, 11 `retired`, 0 `queued`, 0
`redrawn`, 0 `queued_by_eye`. The card's own rule is to take the highest priority row that is not
done, so there was nothing to take. The four cards before this one answered every open item EYE
round 12 named for this lane (ranked fixes 3, 4 and 5) and then re-ran the checks the closed rows
record. Repeating that sweep a fifth time would prove nothing new.

What none of them had done is compare each done row's recorded `sha256` against the file on disk.
That comparison over all 59 entries:

| class | rows |
| --- | --- |
| a file on disk, and its sha is one the row records | 32 |
| a file on disk, and the row records no sha at all | 3 |
| a file on disk that matches no sha the row records | 2 |
| no file on disk (retired candidates and rows whose path is a placeholder) | 22 |

The two mismatches are `ts_exterior` (a 256 x 64 background tileset, checked with
`nes_check --type background`, whose own tool passes 58 of 58 and whose row says so) and
`spr_pp_ui_party`. The second one is a shipped 24 x 32 sprite whose row records a before and an
after drawing, and the file on disk is neither. That is the row this card took.

## 2. What was measured before

`python tools/nes_check.py game/sprites_src/ui/spr_pp_ui_party.png --type sprite` -> PASS, 24x32,
12 tiles, 3 colours, which is why every earlier sweep left it alone: legality was never the problem.

`python tools/palette_synergy.py --scene ui --background output/spr_pp_ui_party_ground.png
--sprite game/sprites_src/ui/spr_pp_ui_party.png --frame-w 24 --frame-h 32 --at 0,0` -> **FAIL, 1
failing pair**: `body $00 and ground $0F are both grey on row 0`. The frame's own fill has no
separation from the black sky band the four party slots are read on, which is the defect the row
was opened for, in a new place: the card that closed the row (t_09e10c47) fixed the outer ring and
left the fix in `output/redraws`, and the sheet that shipped on 2026-10-27 (commit `f0842af9`,
`tools/art/make_ui_nes.py`) spends `$0F $00 $30` with grey as the body.

The old scratch redraw was measured on the same ground and fails too: **FAIL, 2 failing pairs**, the
tiles at 8,8 and 8,16 need `$00 $28`, which no ui sprite palette carries today. Its recorded PASS
was read while `scene_ui` sp1 was `$00 $30 $28`; card `t_299de3bc` re-solved that set and sp1 is
`$0F $00 $30` now. A redraw measured against a palette that has since moved is not evidence.

## 3. The drawing

`tools/art/make_ui_party_v3.py`: 32 rows of 24 marks, `.` transparent, `K` `$0F`, `W` `$30`, `G`
`$00`, validated on load, written to `output/redraws/spr_pp_ui_party.png`. Nothing is scaled,
traced or recoloured, and no entry outside scene_ui sp1 is touched.

What changed is which entry fills the frame:

- `$0F` black is the 1 px outline, which is also the shared backdrop, so the block reads as a cut
  out against the battle screen.
- `$30` white is the fill. It is row 3 on the 2C02's grey ramp, 20.47:1 on the `$0F` ground and 3
  luminance rows away, where the shipped fill was `$00` at 0 rows.
- `$00` grey is the top and bottom bevel and a 6 x 11 head and shoulders silhouette. It is never the
  fill, because the sp1 grey slot is the one the tool reads as row 0 beside the `$0F` ground, which
  is the defect the row was opened for.

The member marker is a silhouette rather than gold: gold `$28` is sp0, the enemy block and the
cursor's row, and the party block's row is sp1. No spec moves, so no gold.

## 4. What was measured after

| measure | shipped 2026-10-27 | this drawing |
| --- | --- | --- |
| nes_check | PASS, 24x32, 12 tiles, 3 colours | PASS, 24x32, 12 tiles, 3 colours |
| palette_synergy | FAIL, 1 failing pair | **PASS, 0 failing pair(s)** |
| body vs ground | `$00` grey, row 0, 0 rows apart | `$30`, row 3, 3 rows apart, 20.47:1 |
| inked 8x8 tiles / uncovered | 12 / 0 | 12 / 0, palettes that fit `[1]` |
| entries | `$00` 609, `$0F` 108, `$30` 51 | `$30` 544, `$00` 112, `$0F` 100 |
| outer boundary on the darkest entry | 108 of 108 (100.0 percent) | 100 of 100 (100.0 percent) |
| drawn pixels | 768 of 768 | 756 of 768, the 12 are the rounded corners |
| gold pixels | 0 | 0 |

The JSON is `output/_party_v3_synergy.json`, `ok: true`, `fail_count: 0`. One diagnostic remains in
it and is worth reading rather than hiding: the per palette pair for sp1 still marks `$00` grey at
row 0 beside the `$0F` ground as `same_hue_row`. That is why grey is confined to the bevel and the
silhouette instead of the fill; the pair the tool records a verdict on is the frame's own body, and
the frame's own body now clears the ground.

## 5. The contact sheet

`python tools/art/make_title_rows_v2.py` -> exit 0, `output/sprites_v2_sheet.png` 1040 x 8640,
102640 bytes, sha256 `c8640c31407654a3fc7264738d33bccf07c09e584a918e178aa77766e246b68c`, against
102547 bytes before this run. The party band is a live read of `output/redraws/spr_pp_ui_party.png`,
and `python output/_sheet_band_proof.py output/sprites_v2_sheet.png
output/redraws/spr_pp_ui_party.png 4 24 32` reports **12096 of 12096 opaque pixels match at 4x**,
frame 0 at 32,3880, so the sheet shows this drawing and not the one it replaced.

## 6. What this card did not do

- No shipped sprite was overwritten. `game/sprites_src/ui/spr_pp_ui_party.png` is untouched and
  `tools/art/make_ui_nes.py` still owns the name; the old scratch redraw is preserved at
  `output/redraws/_bak_party/spr_pp_ui_party_before_v3.png`.
- No scene palette, no `data/ui_layouts.json` check and no gamedev spec was changed.
- No commit was made, no EYE model call was made, and no key or login file was opened.
- Pine was not used. `pine_offload.py --cmd` fails in this interpreter with `PineConfigError`
  (`pinesandbox` is not importable from the Hermes python), and the three checks here are pure
  Pillow loops under a second each, so they ran locally and the Pine claim is not made.

## 7. Q, for gamedev

1. Q1, still open from `t_09e10c47`: `tools/art/make_ui_nes.py` owns the name, so this drawing sits
   in `output/redraws`. May the ui lane take the `$30` fill, `$00` bevel and `$0F` outline into the
   shipped sheet?
2. Q2: the shipped sheet spends `$0F $00 $30` and carries no gold, while check C15 and scene_ui bg2
   name white, grey and gold for the placeholder block. Is the ink outline the block's new rule, and
   does C15 move with it?
3. Q3, still open: `game/sprites_src/ui/screens/ui_battle.png` bakes a placeholder block into all
   four party slots and it disagrees with any sheet drawn over it. Repainting the screen is the ui
   lane's.
