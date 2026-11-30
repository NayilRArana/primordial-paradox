# PP-03 Harbor Storm, take B: `pp_03_quay_storm_v2`

Card AUTO-MUSIC-NEXT (`t_97cda6f1`), musician lane, built 2026-11-05 02:38 to 02:52 UTC.
The delivered take (`assets/audio/pp_03_quay_storm/`) is untouched; this folder is a new
version suffix beside it.

## Why this cue was the weakest

The scan re-ran `tools/hook_score.py` on all 60 scores under `assets/audio` and read the
latest `summary` row per folder out of `data/ear_ledger.csv`, then kept only the cues
`data/audio.json` actually delivers. The live rows, weakest first:

| live cue | delivered asset | hook score | ear total |
| --- | --- | --- | --- |
| PP-03 harbor storm | `pp_03_quay_storm` | **51 / 100** | none on record (scored now: 31 / 60) |
| PP-06 Percy | `pp_06_percy_possessed` | 52 / 100 | none on record |
| PP-01 title | `pp_01_title` | 73 / 100 | 34 / 60 |
| PP-17 boarding | `pp_boarding_v2` | 100 / 100 | 28 / 60 |
| PP-05 small ship | `pp_05_small_ship` | 67 / 100 | 15 / 60 |

PP-03 is the lowest score in the project that is also shipped, and it had never been
through the ear at all, so it is the cue this card took.

## The score table, before and after

Hook meter, `tools/hook_score.py`, melody track `vrc6 pulse a`, same tool and same grammar
(`knowledge/MUSIC-HOOK-GRAMMAR.md`) for both rows:

| criterion | weight | before (`_v1`) | **after (`_v2`)** |
| --- | --- | --- | --- |
| motif coverage | 20 | 5.2 (16% of 191) | **6.3 (19% of 189)** |
| motif returns | 12 | 12.0 (10) | 12.0 (4) |
| hook cell | 10 | 10.0 | 10.0 |
| steps over leaps | 12 | 0.0 (0% steps) | **12.0 (71% steps, 1 leap)** |
| leaps per motif | 8 | 4.0 (0 leaps) | **8.0 (1 leap)** |
| range | 8 | 8.0 (14 st) | 7.2 (20 st) |
| contour | 10 | 0.0 | 0.0 |
| repeated pitch | 6 | 6.0 (3 in a row) | 6.0 (3 in a row) |
| loop length | 6 | 3.0 (48 bars) | 3.0 (48 bars) |
| variation on the third return | 8 | 3.2 (100% same) | 3.2 (100% same) |
| **total** | 100 | **51** | **68** |

Two of the three criteria that still read 0 are ceilings of this cue, not defects:

- **loop length** is 3 of 6 because the score is 48 bars. `data/audio.json` registers PP-03
  as "A minor, 4/4, 160 bpm, 48 bars (72 s)" and gamedev is a head on this project, so this
  card does not change the tempo or the length to buy 3 points.
- **contour** still reads 0 of 4 returns. The cells are written as arches (rise to a peak,
  then fall) and every note on a beat is a chord tone, but the meter finds its motif as a
  two bar phrase and measures the returns of that, so the per bar arch does not register.
- **variation on the third return**: the varied cell `H2V` closes the run on the root
  instead of the third, and the meter still reads it as 100% the same as the first return.

Ear, `tools/ear_critic.py`, one whole file call per row, model named in the table:

| round | file | model | hook | drums | tension | human | variety | structure | total | review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| before | `pp_03_quay_storm.ogg` | gemini-3.5-flash-lite | 7 | 4 | 5 | 3 | 6 | 6 | 31 | `ear_reviews/pp_03_quay_storm_20261105T024725Z.md` |
| round 1 | `pp_03_quay_storm_v2.ogg` | gemini-3.5-flash-lite | 7 | 4 | 5 | 3 | **8** | 6 | **33** | `ear_reviews/pp_03_quay_storm_v2_20261105T025218Z.md` |

No 429 and no 503 arrived, so the model rotation (`gemini-3.5-flash-lite`, then
`gemini-3.5-flash`, `gemini-3.7-flash`, `gemini-3.8-flash`) was not needed; the first model
answered both calls.

## What take B changed, and the measure for each

| change | measure | where |
| --- | --- | --- |
| every statement is an arch with exactly one leap and mostly steps: the harbor tide's own fifth (A to E) followed by the title leitmotif's stepwise fall | steps over leaps 0 to 12 points, leaps per motif 4 to 8, 71% steps and 1 leap | `H0` to `H3`, `H2V` in `final_cues.py` |
| the gale's arpeggio is four notes a bar instead of eight, so the sixteenth pickups that blurred it are gone | motif coverage 16% to 19% off a lead of 191 notes down to 189, while the gale keeps its shape | `ARPS_B` |
| the third statement of every run closes on the root instead of the third | `H2V`, one bar per run | `HOOK_B[6]` |
| the kit now plays a different figure in each 4 bar block and a different one again in each 8 bar block (the 8 bar block ends on the roll and open hat) | four figures cycling by 4 bar block instead of one figure plus a section change, plus the 8 bar block's fill; the block index is `(b % 8) // 4` | the drum block in `storm_v2` |
| the humanization the delivered take never had: articulation to the 1/60 s frame grid, plus or minus 6 velocity, per role envelopes, vibrato and 10 breaths | `humanize_report.json`: 184 of 192 melody notes changed, 2825 envelope points, 10 breaths, 1 grace note, 1 mordent | `tools/humanize.py` |

## The refusals, recorded

The counterpoint gate refused the first two drafts of this take, and both refusals are in
the numbers above rather than hidden:

| draft | CP-01 raw clashes on a strong beat | CP-09 parallel perfect intervals |
| --- | --- | --- |
| delivered `_v1` | 0 | 0 |
| take B draft 1 (five note cells, 10 step arpeggio tops) | 24 | 5 |
| take B draft 2 (four note cells, gale shortened) | 7 | 6 |
| **take B delivered** | **0** | **0** |

What fixed it: the arpeggio's top note is short so no chord tone is held across a strong
beat; the cells' on-beat notes are chord tones; and the rolling section (bars 41 to 48)
keeps the delivered take's own melody note for note, because every rewrite of it put a
passing tone on a strong beat against the `Am G/B F Dm/F Bb G/B E E` run. That is also why
the delivered take scores 68 and not the 71 the refused draft 3 measured: 3 hook points
were available from the rolling section and they cost 7 clashes on the beat.

## 2A03 plus VRC6, tempo, and the loop

- Five chip voices were used as the layout defines them: vrc6 pulse a 189, vrc6 pulse b 64,
  vrc6 saw 88, pulse 1 624, pulse 2 127, triangle 336, noise 704, dpcm 281 notes.
- 160 bpm, 4/4, 48 bars, 72.000 s at 44.1 kHz: the three numbers `data/audio.json`
  registers for PP-03, unchanged.
- Loop: `periodicity_max_abs_diff_first_second` 0.0, `periodicity_max_abs_diff_whole` 0.0,
  `periodicity_rms_diff_db` -180.0, `periodicity_share_samples_differing` 0.0, and the
  decoded stream's `seam.verdict` is `clean` with a wrap jump of -48.36 dBFS and a level
  delta of -0.52 dB over 72.000 s.
- Master: -14.06 LUFS integrated, -1.29 dBTP true peak, mean -12.4 dB.
- `cue_gate.py --no-baseline` on the score: PASS, 0 and 0, exit 0. The same gate on
  `pp_03_quay_storm_v2_humanized.mid`: PASS, 0 and 0.

## What this does not claim

- **No person has heard it.** The ear that scored it is a model, and it has now returned
  nearly the same six integers for two takes of the same cue; the +2 is on variety only and
  is a hint, not a verdict.
- Three of the ear's five suggested changes were not taken, and the reason is the loop:
  its change 5 asks for a three frame volume drop-out on the last beat, which is exactly the
  seam defect the card's check forbids; its change 2 asks for vibrato on pulse 1, which is
  the ostinato and carries none; its change 3 asks for a pitch bend on the saw, which no
  2A03 or VRC6 register does. The 32nd roll it asked for at bar 8 already exists in the
  block's last bar.
- **It is not wired.** `data/audio.json` still delivers `pp_03_quay_storm.ogg` for PP-03.
  Re-pointing a cue row is gamedev's call, not this card's.
- The remaining hook points (loop length 3, contour 10, variation 4.8, range 0.8) are the
  length spec and the meter's own motif detection, not something this melody can buy back
  without the changes this file says it refuses.

## Files

| file | what it is |
| --- | --- |
| `pp_03_quay_storm_v2.mid` | the score, eight track chip layout (delivered candidate) |
| `pp_03_quay_storm_v2_humanized.mid` | the chip legal humanization, gate PASS |
| `pp_03_quay_storm_v2_master.wav` | the mix master, 72.000 s |
| `pp_03_quay_storm_v2.ogg` | the stream, -14.06 LUFS / -1.29 dBTP |
| `pp_03_quay_storm_v2.mp3` | MP3 of the same master |
| `pp_03_quay_storm_v2_loop.json` | the loop point and the seam measurement |
| `build_report.json`, `hook_report.json`, `humanize_report.json` | every number above |

## Reproduce

    .venv/Scripts/python.exe tools/counterpoint/final_cues_build.py --cue storm2 \
        --asset-dir assets/audio/pp_03_quay_storm_v2

    .venv/Scripts/python.exe tools/hook_score.py \
        assets/audio/pp_03_quay_storm_v2/pp_03_quay_storm_v2.mid

    .venv/Scripts/python.exe tools/humanize.py \
        assets/audio/pp_03_quay_storm_v2/pp_03_quay_storm_v2.mid \
        assets/audio/pp_03_quay_storm_v2/pp_03_quay_storm_v2_humanized.mid

The builder refuses a folder that already holds a `.wav` or `.ogg`, so a rebuild needs a new
folder name. `--cue storm` still builds the delivered take unchanged.
