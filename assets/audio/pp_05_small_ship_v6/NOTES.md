# PP-05 "Small Ship" v6, notes. Card AUTO-MUSIC-NEXT (t_7473f5bb), written 2026-10-27.

The cue picked is PP-05 Small Ship, and the reason is in the ledger rather than in a preference:
`data/ear_ledger.csv` today carries v5 at 32 (hook 7, drums 4, tension 5, human 3, variety 6,
structure 7) and `pp_05_small_ship/pp_05_small_ship.mp3` (v1, the file `data/audio.json` still
names for PP-05) at 15, the floor of the whole set. The ear axes that have never moved on this
cue are drums 4 and human 3, and the hook meter was stuck at 94 by one criterion that turns out
to be a bug in v5: `build_pp05_v5.py` defines `vary_third_return` and never calls it, so the
third statement of the hook ships as a copy and the meter scores it 3.2 of 8.

v1, v2, v3, v4 and v5 are untouched. Every file in this folder carries `_v6`.

## The score table, before and after

Same judge for every row: `gemini-3.5-flash`, one call per row, whole file, this session
(2026-10-27 23:00 to 23:06 UTC). The v5 row was re-read today rather than reused.

| read | file | hook | drums | tension | human | variety | structure | total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| before, v5 | `pp_05_small_ship_v5.mp3` | 7 | 4 | 5 | 3 | 6 | 7 | 32 |
| round 1, v6 | `pp_05_small_ship_v6.mp3` | 7 | 4 | 4 | 3 | 6 | 5 | 29 |
| round 2, v6 (shipped) | `pp_05_small_ship_v6.mp3` | 7 | 4 | 5 | 3 | 7 | 6 | 32 |

Reviewed files: `ear_reviews/pp_05_small_ship_v5_20261027T230038Z.md`,
`ear_reviews/pp_05_small_ship_v6_20261027T230540Z.md` (round 1),
`ear_reviews/pp_05_small_ship_v6_20261027T230646Z.md` (round 2).

What the three rows say honestly: the ear total did not move (32 to 32), variety gained a point
and structure lost one. Round 1 read 29 because the first cut of the ending dropped pulse 2,
VRC6 pulse b and VRC6 saw for the last two beats of bar 32, and the judge heard the loss of
structure. Round 2 kept the counter voice drop and thinned the bed instead of cutting it, which
returned tension and structure.

Hook meter (`tools/hook_score.py`, melody track `vrc6 pulse a`):

| file | score | bars | returns | coverage | third return |
| --- | --- | --- | --- | --- | --- |
| `pp_05_small_ship_v5.mid` | 94 / 100 | 32 | 7 | 55% | 3.2 of 8, 100% the same |
| `pp_05_small_ship_v6.mid` | 98 / 100 | 32 | 7 | 55% | 8.0 of 8, 75% the same |

That is the one measurement in this card that is deterministic and that moved: the meter's own
remedy ("change the ending") is what bars 9 and 10 now do.

## What changed, and the measure for each

| change | measure | check |
| --- | --- | --- |
| the third return is varied: bar 10 ends G4 F4 in the statement and A4 G4 on the third return, two rising steps instead of two falling ones | meter third return 3.2 to 8.0 of 8, similarity 100% to 75% | `hook_report_v6.json`, `build_report_v6.json` `third_return` |
| the kit is rewritten over all 32 bars: ghost snares on the offbeats, a kick push on every fourth bar, a 16th hat burst at the end of each 4 bar phrase, a snare roll into every 8 bar boundary (bars 7, 15, 23, 31), descending toms on 8, 16, 24 and 32 | 326 noise and 223 dpcm hits, 64 velocity steps on each, 6 noise pitches, rungs at 2 bars 16, 4 bars 8, 8 bars 4, 16 bars 2 | `build_report_v6.json` `kit` |
| the whole lead is humanized, not only the new bars: start nudges on 51 of 101 notes, gate lengths 14 to 46 ticks short, a velocity contour per phrase, a 2 in 5 per note spread | 51 nudged notes, vibrato on 21 held notes | `build_report_v6.json` `human` |
| delayed vibrato on every held note, depth 12 in the A sections and 14 in the development and reprise, onset 1 eighth | CC1 and CC20 written per held note, renderer reports "vibrato on 21 melody notes" | render log |
| VRC6 pulse a duty 5 through bars 17 to 24 and 3 elsewhere, so the B section changes colour | CC12 at bars 17 and 25 | `build_report_v6.json` `human.duty` |
| bars 17 to 24: the whole note bass becomes an eighth note pedal on the bar's own root, with a fifth lift on the last eighth | 8 notes replaced by 64 | `build_report_v6.json` `bass` |
| tasteful dissonance: bar 27 adds Bb3, the flat ninth of A7, on VRC6 pulse b, resolved down by step to A3 on the bar 28 downbeat, prepared by the chromatic climb already in v5 (rule F1 of `knowledge/MUSIC-DISSONANCE.md`) | 2 notes, one suspension and one resolution | `build_report_v6.json` `colour` |
| bar 32 beats 3 and 4: the counter voice drops, VRC6 saw and pulse 2 thin to level 4, the triangle answers with an F2 pickup on the and of 4 | 8 notes dropped, 1 pickup | `build_report_v6.json` `ending` |

## 2A03 plus VRC6, and the loop

- 8 voices: 2A03 pulse 1, pulse 2, triangle, noise, DPCM; VRC6 pulse a, pulse b, saw. 1214 notes
  in the MIDI, 8 voices rendered. Nothing is added to a channel that already holds a note on the
  same tick; the pulse b ninth is placed only where that voice is free.
- Tempo 128.000 bpm, 32 bars of 4/4, which is the 126 bpm family and exactly 60.000 s, the length
  `knowledge/DEMO-SCRIPT.md` times the scene against. The tempo is v5's, unchanged.
- `render_chip.py --loop-bars 32 --humanize`: 60.000 s, 2646000 samples, peak -1.00 dBFS, rms
  -18.22 dBFS, renderer v2, soft limiter, seam sample difference 0.
- `check_seam_v6.py pp_05_small_ship_v6.wav 32 128` is the v5 seam checker run against this file:
  the loop point is sample 2646000 and the seam jump is reported below in the check log.

## What this version does not claim

- The ear is a rough listener. Its total for v5 and v6 is the same number, and the same judge
  has been recorded swinging 14 points between models in `knowledge/EAR-LOOP-2026-10-24.md`. The
  drums 4 and human 3 it keeps giving every tracker render in this project are not a defect this
  card fixed; they are what that axis reads for chip audio at all.
- `data/audio.json` still names `pp_05_small_ship/pp_05_small_ship.ogg` for PP-05, which is v1.
  Re-pointing a cue row is a gamedev decision, not a musician one, and `knowledge/MUSIC-CUE-LEDGER-2026-10-26.md`
  records the drift. This card changed no cue wiring.

## Files

- `build_pp05_v6.py`, `build_report_v6.json`, `ear_run.py` (the loop runner, one file per call)
- `pp_05_small_ship_v6.mid`, `pp_05_small_ship_v6.wav`, `pp_05_small_ship_v6.mp3`,
  `pp_05_small_ship_v6.ogg`, `pp_05_small_ship_v6_loop.json`, `hook_report_v6.json`
- `check_seam_v6.py`, `check_seam_v6.log`
