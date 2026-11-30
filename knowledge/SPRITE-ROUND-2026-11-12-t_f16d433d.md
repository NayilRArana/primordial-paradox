# SPRITE ROUND, 2026-11-12, card t_f16d433d

Card `t_f16d433d` AUTO-SPRITE-NEXT (automatic balancer). No row moved to `done`, and this page says
exactly why with today's numbers, because every open row in `data/sprite_redraw_queue.json` is now
held by a gamedev question rather than by an unread drawing.

## 1. The rows above the ones that can move, re-measured today

`spr_title_konrad` and `spr_title_zander` are the only open P1 rows. Both sit on the car's glass pane.
The car sheet has been rewritten since the wall was first recorded, so the wall was measured again
before it was trusted.

- `game/sprites_src/title/spr_title_car.png`, mtime 2026-10-27 06:34, 192 x 32, 598 bytes,
  sha256 `6525913013b3b97dc4acbd5a008b55911eb6338877fbb099be2bc537459cae90`,
  carries four RGBA values and three opaque entries: `$20` `#f8f8f8` 1203 px, `$0B`
  `#005800` 987 px, `$0C` `#004058` 972 px.
- The pane the busts stand on, x 11 to 25 and rows 8 to 15, is 120 pixels: `$0C` 103, `$20` 14,
  transparent 3. The 14 are the diagonal reflection streak. The numbers are the same as the ones
  cards `t_b15e9c7a`, `t_a61c01b7` and `t_255c054d` recorded, so the car repaint moved the body
  fill and left the pane where it was.

Why no drawing can change that verdict, read in the tool rather than argued:

- `tools/palette_synergy.py:248` `ground_pixels(background, x0, y0, frame_w, frame_h)` walks the
  whole frame box and counts every pixel with alpha, so the ground set is the box, not the pixels
  under the sprite's opaque marks. A bust cannot dodge the streak by drawing ink over it.
- R1 is asked once per ground entry. `$0C` to `$20` are two luminance rows apart at the ends of the
  grid, so an entry has to clear either two rows from both (impossible: the two grounds are the ends)
  or 3:1 from both. With `$0C` at luminance 0.044 and `$20` at 0.913, that band is luminance 0.232
  to 0.271.
- None of the four title sprite rows carries an entry in that band: sp0 `$0F $00 $28`, sp1 `$09 $00
  $20`, sp2 `$0C $10 $20`, sp3 `$0C $0B $20`. `$00` at 0.202 is short on the glass at 2.68:1, `$10`
  at 0.502 is short on the streak at 1.79:1, and R7 set_member refuses any master entry that is not
  in those rows.

So the blocker is not the choice among twelve entries, it is that no legal entry exists. It stays
posted as the Q card `t_b15e9c7a` wrote, and both rows stay `queued`. This card decided nothing here.

## 2. The other open rows, and the question each one waits on

| row | priority | status | what is missing |
| --- | --- | --- | --- |
| `spr_title_konrad` | P1 | queued | the pane question above |
| `spr_title_zander` | P1 | queued | the same pane, same arithmetic |
| `spr_pp_portrait_percy` | P2 | redrawn | Q1, Q2 and Q1b: the ui scene carries no skin entry, and whether a framed 48x48 panel is a figure |
| `spr_pp_portrait_prometheus` | P2 | redrawn | the same three questions |
| `ts_exterior` | P2 | queued_by_eye | a background tileset, judged by the background rule, not a 16x16 character redraw |
| `cand_r18_portrait_zeus`, `_kronos`, `_percy` and the six plate rows | P2 | queued_by_eye | candidate cells with no gamedev ruling, so nothing is promoted |

The cone is the one P1 defect this lane still owes the eye, and it is still not landable: measured
today, `game/sprites_src/title/spr_title_cone.png` (mtime 2026-10-27 06:34, sha256 `1f1b9bd5...`)
spends one entry, `$20` on 1246 pixels, while `output/redraws/spr_title_cone.png` (mtime 2026-10-25
01:20, sha256 `b74f3141...`) spends three, `$00` 704, `$10` 448, `$28` 200. EYE round 12 fix 3 stands
as written. Landing it is the row's own Q3 (may the cone be judged on sprite palettes rather than on
band bg3), which is gamedev's.

## 3. What this card did change

`data/sprite_redraw_queue.json`, written in place with no backup copy: a `remeasured_2026_11_12`
block on `spr_title_konrad` and on `spr_title_zander` carrying the car sha256 prefix, the pane counts,
the luminance band and the reason no entry clears it, so the next lane does not spend a card measuring
the same pane again. No status, priority or number of any other row was touched.

## 4. Checks

- The queue re-reads as valid JSON and every row count is unchanged: 52 entries, 36 done, 10
  queued_by_eye, 2 queued, 2 retired, 2 redrawn.
- `python -m pytest tests/test_project.py -q -k "dash or queue"` run after the write.
- No long dash in this page or in the two rows written.
