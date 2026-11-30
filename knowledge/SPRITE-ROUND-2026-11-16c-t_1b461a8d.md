# SPRITE ROUND, 2026-11-16c, card t_1b461a8d

AUTO-SPRITE-NEXT. The card opened with no row to take: 60 entries, 49 done, 11 retired, 0 queued,
0 queued_by_eye. This is the eighth AUTO-SPRITE-NEXT card in that position (t_88ef0b76, t_1667e370,
t_c1304b63, t_4d48f314 and their predecessors), so instead of inventing a row the card did two
things a closed queue has never had done: it re-ran the claim every done row makes, on the shipped
file, and it ran the one contrast instrument the queue names but no card has ever run over the tree.

## 1. Every done row, re-run on the shipped file

Tool: `output/_reclose_t_1b461a8d.py`, log `output/_reclose_t_1b461a8d.log`, report
`output/_reclose_t_1b461a8d.json`. For each done row it takes every PNG the row names (`path`,
`files`, `after.file`), lets `tools/nes_audit_all.py classify_asset()` and `declared_backdrop()`
decide the checker type and the backdrop, and calls `tools/nes_check.py check()` in process, so the
re-run cannot drift from the audit.

    rows: 49 done of 60 entries, 48 PASS, 0 FAIL, 1 UNMEASURED, 50 sheet(s) measured
          (background 3, sprite 47), 0 problem(s)

The one UNMEASURED row is `runtime_role_colours_not_2c02`, which is not a sprite at all: it names
`.gml` and a JSON table, and its own check command is `python tools/check_runtime_palette.py`. Run:
exit 0, `check_runtime_palette: PASS`, log `output/_runtime_palette_t_1b461a8d.log`. So 49 of 49
done rows are confirmed on disk, with 0 problems, and no pixel was repainted to get there.

Two rows name their shipped sheet only in prose, and both were resolved by size, not by guess:

| row | sheet | size | how |
| --- | --- | --- | --- |
| cand_r18_zeus_ow_walk | game/sprites_src/chars/zeus_ow_walk8.png | 256x16 | the size its `after` block states |
| cand_r18_kronos_ow | game/sprites_src/chars/kronos_ow24.png | 16x24 | the size its `after` block states |

A size that disagreed would have left the row UNMEASURED, and the script refuses the attribution
rather than measuring a sheet the row did not mean.

## 2. The project audit, and the contact sheet

`python tools/nes_audit_all.py`, log `output/_audit_t_1b461a8d.log`:

    nes_audit_all: PASS  206 file(s), 24 failing (sheet 20, capture 4), 0 unmeasured
    synergy: 10 pair(s), 0 gated failure(s), 3 advisory (report output/palette_synergy.json)
    class asset    155 file(s), 155 pass,   0 fail, a shipped art source under game/sprites_src, GATED

`python tools/art/make_title_rows_v2.py`, log `output/_sheet_t_1b461a8d.log`: the contact sheet is
regenerated at `output/sprites_v2_sheet.png`, 1040x8640, 102640 bytes, sha256
`c8640c31407654a3fc7264738d33bccf07c09e584a918e178aa77766e246b68c`, byte identical to the sheet the
previous card recorded, because no art moved and the tool is deterministic.

## 3. The measurement no card had run: contrast on the ground it stands on

The queue says of one row, in its own words: "contrast_check.py is the tool that can settle it and no
card has run it on this sheet yet." No row's check block names SPRITE-CRAFT 12.1 either; every check
block names `nes_check.py` and `palette_synergy.py`. So the floors in `tools/art/contrast_check.py`
(outline 3.0 : 1, largest fill 2.0 : 1, dark tone 8.5 blob test) have never been asked of the shipped
tree, and this card asked them.

Tool: `output/_pairground_t_1b461a8d.py`, report `output/_pairground_t_1b461a8d.json`. The ground is
not a default: the pair list comes from `tools/palette_synergy.audit_entries()`, the project's own
declaration of which sprite is drawn in which scene, and the ground is the most common colour in the
pixels the sprite's own footprint covers in that scene's frame.

    pairs: 29, PASS 0, FAIL 24, UNMEASURED 5
    by rule: outline 21, blob lightest entry 20, background entry 15,
             blob interior dark 13, grid steps 7, blob rows without dark 6, blob dark runs 1

The overworld cast, ground `#7c7c7c` read from the 16x16 footprint at 128,112 of
`southampton_sample_frame.png`, which is the street the party stands on:

| sprite | darkest tone | outline ratio | floor |
| --- | --- | --- | --- |
| percy_ow_v2 | $02 navy, 908 px | 2.91 : 1 | 3.00 |
| konrad_ow_v2 | $07 dark red, 806 px | 2.34 : 1 | 3.00 |
| zander_ow_v2 | $01 blue, 674 px | 2.09 : 1 | 3.00 |
| hadrian_ow_v2 | no outline fail | passes | 3.00 |

hadrian_ow_v2 fails differently and more plainly: `background entry #7c7c7c $00 120 px` means 120
pixels of his own sheet are the same grey as the street he walks on, and `grid steps 0` from that
entry. The battle cast reads the same way on the deck ground: `percy_battle` largest fill `$12` is
1.34 : 1 against `$00`, floor 2.00.

What this does and does not prove. It proves the numbers and it proves nobody had measured them. It
does not make 24 rows, for three reasons this card states rather than hides:

1. Two of the seven grounds are read without a declared position. The battle pairs declare no `at`,
   so their ground fell back to the most common colour of the whole frame, which is `#000000`; charged
   against black, a black outline reads 1.00 : 1 and is counted, correctly for that ground and wrongly
   for the deck the party actually stands on. The overworld and title numbers stand; 8 of the 24 fails
   are provisional.
2. The five UNMEASURED pairs are the ship room, whose background is `game/sprites_src/env/ts_ship.png`,
   a tileset with no pixels under the declared footprint at 64,64, so there is nothing to read there.
   That pairing is judged by `palette_synergy` on the scene, not on a frame.
3. The rule conflicts with the one the project gates on. ART-BIBLE RULE 0 point 2 asks for 2 rows OR
   3:1 on the BODY, and `palette_synergy` passes these sheets. SPRITE-CRAFT 12.1 asks for 3.0 : 1 on
   the OUTLINE and 2.0 : 1 on the largest fill. A sheet can clear one and fail the other, and this
   card's cast does exactly that. Which of the two is the shipping bar is a gamedev ruling, so no row
   was opened and no pixel was repainted on the strength of a disputed floor.

## Q: for gamedev

- Q1 is `tools/art/contrast_check.py` a shipping gate or a design aspiration? If it is a gate, 21
  declared pairs need their outline entry moved (the cheapest fix, one entry per sheet), and the
  queue needs those rows created by whoever owns priority. If it is an aspiration, the tool's
  docstring should say so, because it currently reads as a rule with floors, and a card that trusts
  it will open rows on it.
- Q2 the battle pairs in `tools/palette_synergy.audit_entries()` declare no position (`at` is null),
  so no frame can say what those four figures stand on. Should they carry one? Without it, every
  ground-based measurement of the battle cast is a fallback.

## Pine

Not used. `python pine\pine_offload.py --cmd ...` returns `done tests-0 error` before the command
runs, as cards t_3adaf20a and t_4d48f314 recorded, so every check above ran on this PC with the
project venv.

## Files this card wrote or touched

- `output/_reclose_t_1b461a8d.py`, `.json`, `.log`, new.
- `output/_pairground_t_1b461a8d.py`, `.json`, `.log`, new.
- `output/_runtime_palette_t_1b461a8d.log`, new.
- `output/_audit_t_1b461a8d.log`, `output/_sheet_t_1b461a8d.log`, new.
- `output/_contrast_t_1b461a8d.py`, `.json`, `.log`, new: the first, coarser sweep, kept because it
  is the run that established that the grounds must come from a pairing and not from a default.
- `output/sprites_v2_sheet.png`, regenerated, byte identical.
- `data/sprite_redraw_queue.json`: block `auto_sprite_next_2026_11_16_c`, `updated_by` and
  `updated_on` moved to this card. No entry's status changed, because no row was open. The file is
  written at the 1 space indent it had on disk when this card opened, and the pre-edit copy is kept
  at `data/sprite_redraw_queue.json.bak-20261116-t_1b461a8d`; a deep comparison of that copy against
  the file now reports 0 differences once this card's block and the two updated fields are set aside,
  which is how this card shows it added a block and moved nothing else. The file's git diff against
  HEAD is large for reasons older than this card, because HEAD still holds the 2026-10-24 content at
  a 2 space indent.
- `knowledge/NES-AUDIT.md`, rewritten by the audit's own run.
- this page.
