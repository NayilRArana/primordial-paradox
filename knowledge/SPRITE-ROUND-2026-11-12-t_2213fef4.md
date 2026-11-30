# SPRITE ROUND 2026-11-12, card t_2213fef4 (AUTO-SPRITE-NEXT)

Two rows left the queue as `done`: `spr_pp_portrait_percy` and `spr_pp_portrait_prometheus`,
both P2, both at `redrawn` when this card started. No other row's status changed. The queue now
holds 52 rows, 41 `done` and 11 `retired`, with nothing open.

## Why these two and no others

They were the only two rows in the queue that were not `done` or `retired`. Every higher row was
already closed by the 2026-11-12 rulings (`knowledge/PALETTE-RULINGS-2026-11-12.md`, gamedev card
`t_8df7aab4`): `spr_title_konrad` and `ts_exterior` done, the nine R18 candidates retired, and
`spr_title_zander` done by card `t_8cc3afaa`.

The drawing those two rows were waiting for landed on card `t_299de3bc`, commit `7f0b40b7`: every
`$02` pixel of the three dialogue busts became transparent, `scene_ui.json` sp2 became
`$0F $28 $36` and sp3 `$0F $30 $36`. What was left on the two rows was the measurement, and this
card took it.

## Measured 2026-11-12 on the landed tree

| reading | percy | prometheus |
| --- | --- | --- |
| sheet | 48x48, 36 tiles | 48x48, 36 tiles |
| entries before | 4 (`$02 $0F $30 $36`) | 4 (`$02 $0F $28 $36`) |
| entries after | 3 (`$30` 434 px 42.1, `$0F` 409 px 39.7, `$36` 187 px 18.2) | 3 (`$0F` 352 px 38.9, `$28` 334 px 36.9, `$36` 219 px 24.2) |
| panel | `$02` was 1478 px, 64.1 percent | `$02` was 62.2 percent |
| transparent now | 1274 px | 1399 px |
| `nes_check --type sprite` | PASS, 3 colours, 0 off palette | PASS, 3 colours, 0 off palette |
| `palette_synergy --scene ui` on the ruled ground | 0 of 12 sprite pairs failing, body `$30` row 3, `palettes that fit [3]` | 0 of 12 sprite pairs failing, body `$28` row 2, `palettes that fit [2]` |
| sha256 | `f83c3bc8de7ff083...` | `cd4ee4270a1ca57b...` |

The `palette_synergy` command is the one the ruling names, run on the ground the ruling names:

    python tools/palette_synergy.py --scene ui --background output/spr_pp_portrait_ground_map.png \
      --sprite game/sprites_src/chars/spr_pp_portrait_<name>.png --frame-w 48 --frame-h 48 --at 0,0

It still prints `FAIL, 2 failing pair(s)` on each sheet and neither pair is the drawing: a
`set_member` on `$20` and a `palette_count` on the frame's background area, both from the ground
crop's own white. Measured this card, the crop is `$0F` on 2112 px, `$00` on 176 px and `$20` on
16 px, and all 16 of those sit in one 4x4 block at the crop's top left corner, which is the 3x
capture's downscale and not a colour the game paints. That is the pair section 3.1 of the ruling
attributes to the capture.

## The contact sheet

`output/sprites_v2_sheet.png` was rebuilt with `python tools/art/make_title_rows_v2.py`:
1040x5888, 69101 bytes, sha256 `db946f62526718aec6aabc91733e03e8b20fad59e818665ab2e3e6eced5c6dfd`.
Its dialogue busts band reads the three shipped sheets rather than drawing them again, so the band
carries the panel-out drawing at 2x in the order guard, percy, prometheus.

One thing found while regenerating it and fixed in the tool: the band's label still said
`4 ENTRIES EACH` for sheets that now carry three. The label is clipped at the canvas edge after
about 31 glyphs, so the stale words were never on the sheet (measured: reverting the text and
re-rendering leaves the PNG byte identical), but the string in `make_title_rows_v2.py` now says
`3 ENTRIES EACH, THE $02 PANEL OUT`.

## What this card did not do

- No judged row for the portraits. The ground file they are judged against is untracked, and
  `tools/scene_palette_set.py` `audit_rows()` hard fails on a judged row whose frame is not on
  disk, which is the same reason card `t_299de3bc` gave. The gate therefore still cannot see the
  three bust sheets, and that is written in both rows' `status_note`.
- No commit. `data/` is a consequential class in `manager/guard/suite_config.json`, so the queue
  edit waits on disk for a lane that is not this one, the same as the gamedev queue edit before it.
- No rule, palette entry, scene row or other sheet was touched.
