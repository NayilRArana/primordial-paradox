# SPRITE ROUND, 2026-11-16b, card t_3adaf20a

AUTO-SPRITE-NEXT. The card opened with one row queued, took it, and closed it without
drawing anything, because the row's defect was in the probe and not in the art.

## The row

- id `bg_battle_ship_office`, priority P2, status was `queued_by_eye`, opened 2026-11-16 by
  card `t_c1304b63` from its unrowed sweep.
- It named nine shipped sheets and 152 problems: seven battle plates, `env/halls/halls_tiles`
  and `env/ts_ship`.
- Its own `status_note` carried the precondition: gamedev owns whether the seven battle plates
  may be repainted, because they are drawn by `tools/art/make_battle_bg.py` and
  `tools/art/make_battle_scenes.py`. So the first act was to measure, not to draw.

## What was actually wrong

Nothing, in the art. `output/_unrowed_t_c1304b63.py` called `tools/nes_check.py` with no
`--backdrop`. The checker's documented fallback is "the most common colour in the image", so
every 16x16 area was judged against a mid tone instead of the black the art paints.

Every one of the nine declares its own backdrop in its sidecar:

    "backdrop": {"hex": "#000000"}     bg_battle_*.json
    "backdrop": {"role": "ink", "entry": 15, "hex": "#000000"}     halls_tiles.json
    "backdrop": {"entry": 15, "hex": "#000000"}     ts_ship.json

`tools/nes_audit_all.py` already reads that declaration (`declared_backdrop()`), and its
docstring says why: a background's backdrop is a property of the frame and cannot be guessed
from a sheet. A bare `nes_check` call is the only reader that guesses.

Measured with the declared backdrop:

| sheet | before (guessed backdrop) | after (declared #000000) |
| --- | --- | --- |
| bg_battle_corridor | 19 problems | PASS |
| bg_battle_deck_night | 16 problems | PASS |
| bg_battle_quay_dusk | 28 problems | PASS |
| bg_battle_quay_town | 39 problems | PASS |
| bg_battle_ship_deck | 27 problems | PASS |
| bg_battle_ship_office | 40 problems | PASS |
| bg_battle_wardroom | 34 problems | PASS |
| env/halls/halls_tiles | 2 problems | PASS |
| env/ts_ship | 3 problems | PASS |

The two diagnostics that name the misread, kept verbatim:

    backdrop #a81000 (the most common colour in the image)
    [background_area] area 0,48 16x16 area at 0,48 carries 4 colours besides the backdrop

    backdrop #ac7c00 (the most common colour in the image)
    [background_area] area 48,48 16x16 area at 48,48 carries 4 colours besides the backdrop
    colours: #000000 #3cbcfc #a4e4fc #f8f8f8

The four colours in the halls window area are ink plus the three entries of the window group
(`sea_3`, `sea_4`, `paper`). That is exactly what the rule allows: three besides the backdrop.
Charged against gold `#ac7c00` instead of ink, the same legal area reads as four.

## The evidence

- Per sheet: `python tools/nes_check.py <path> --type background --backdrop "#000000"` on each
  of the nine, all PASS, backdrop reported as `#000000 (declared)`.
- Project audit: `python tools/nes_audit_all.py`, log `output/_audit_t_3adaf20a.log`:

      nes_audit_all: PASS  206 file(s), 24 failing (sheet 20, capture 4), 0 unmeasured
      class asset    155 file(s), 155 pass,   0 fail, a shipped art source, GATED
      synergy: 10 pair(s), 0 gated failure(s), 3 advisory
      exit: 0

  The page `knowledge/NES-AUDIT.md` was rewritten by that run and lists all nine on the pass
  list. The 24 failures left are `sheet` and `capture` only, both advisory by the tool's own
  scope rule (a 3x contact sheet and a window capture measure the viewing path, not the art).
- Corrected unrowed sweep: `output/_unrowed_t_3adaf20a.py`, log
  `output/_unrowed_t_3adaf20a.log`, 110 unrowed sheets of 155 PNGs under `game/sprites_src`,
  110 measured, 0 failing, 0 unmeasured. It decides the rule and the backdrop with
  `nes_audit_all.classify_asset()` and `nes_audit_all.declared_backdrop()`, so it cannot drift
  from the audit. The count is 110 and not the 114 the previous card recorded because four of
  the nine are named inside this row's own `same_defect_in` block.
- Contact sheet: `output/sprites_v2_sheet.png`, rebuilt by `tools/art/make_title_rows_v2.py`,
  1040x8640, 102640 bytes, sha256
  `c8640c31407654a3fc7264738d33bccf07c09e584a918e178aa77766e246b68c`, identical to before the
  rebuild because no art moved and the tool is deterministic. The sheet carries sprite bands;
  it has no band for a 256x168 background plate, so the nine are proven on the audit page.
- `palette_synergy`: the row is a background, not a figure on a ground, so R1 to R3 have no
  pairing to measure. The audit's own synergy pass ran inside the command above and reported
  0 gated failures, 3 advisory.
- No pixel under `game/sprites_src` was written. That tree was already dirty when the card opened
  (eight tracked files, all last written before this card: `chars/kronos_ow24.png` 2026-11-12,
  `chars/percy_man_1_ow24.png`, `percy_man_2_ow24.png`, `percy_man_3_ow24.png`, `percy_ow24.png`,
  `weapons/spr_pp_adamantine_scythe.png` 2026-11-13, `weapons/spr_pp_bident.png`,
  `weapons/spr_pp_trident.png`, plus two untracked `env/halls` text files from 2026-10-26). None of
  them is this card's, and `env/halls/halls_tiles.png` still carries its 2026-10-26 timestamp.

## Pine

Attempted twice:

    python pine\pine_offload.py --cmd "print(1+1)"
    python pine\pine_offload.py --cmd "print('pine ok')"

Both print `done tests-0 error` and return before the command runs, so every check above ran
on this PC with the project venv. Recorded so the next card does not spend the same minutes.

## Q: for gamedev

- Q1 who owns the seven battle plates if they ever need a repaint. Nothing was repainted this
  card, so no answer is owed for this row; the question stays on the row.
- Q2 should `tools/nes_check.py` read the sibling sidecar when `--backdrop` is omitted? It
  guesses today, and that guess is how this row opened as a false FAIL. The fix would move what
  every unpinned caller measures, so it is gamedev's call and would be its own card. This card
  deliberately did not change the checker.

## Files this card wrote or touched

- `data/sprite_redraw_queue.json`: row `bg_battle_ship_office` `queued_by_eye` to `done`, its
  check command gains `--backdrop "#000000"`, its `status_note` records the before and after,
  a new top level block `auto_sprite_next_2026_11_16_b`, `updated_by` and `updated_on` moved to
  this card. Queue after: 60 entries, 49 done, 11 retired, 0 open.
- `output/_unrowed_t_3adaf20a.py` and `.log`, new.
- `output/_audit_t_3adaf20a.log`, new.
- `output/_sheet_t_3adaf20a.log`, new.
- `output/sprites_v2_sheet.png`, rebuilt, byte identical.
- `knowledge/NES-AUDIT.md`, rewritten by the audit's own run.
- this page.
