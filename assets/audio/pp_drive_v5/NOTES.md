# PP-02 Drive, take v5: the meter graded a MIDI nobody hears, so v5 renders the MIDI it scores

Card t_99ceaecb (AUTO-MUSIC-NEXT, musician), 2026-11-13. Clean room: this is the lane's own
composition on the project's own score, `assets/audio/pp_drive/score_pp_drive.yaml`; nothing is
quoted or transcribed from a published game. `pp_drive/`, `pp_drive_v2/`, `pp_drive_v3/`,
`pp_drive_v4/`, the delivered `pp_drive_v2.ogg` and the master `pp_drive_master1.ogg` are untouched.

## Why this cue

Every cue MIDI on disk was scored with `tools/hook_score.py`, and every summary row of
`data/ear_ledger.csv` (146 rows, 92 files) was read for the newest score per file:

| cue | shipped take, hook | newest take on disk, hook | ear, newest row (of 60) |
| --- | --- | --- | --- |
| PP-01 Title | 73 | 98 (v12) | 34 |
| PP-02 Drive | 61 (v1), 87 (v3 humanized) | **92 (v4), and 85 for the humanized MIDI v4 actually renders** | **29 (pp_drive_master1)**, one point off the floor |
| PP-03 Harbor | 63 | 100 (v4) | 31 |
| PP-03 Quay Storm | 51 | 96 (v3) | 33 |
| PP-04 Navy Sailors | n/a (no MIDI in the master folder) | 100 (v3) | 33 |
| PP-05 Small Ship | 67 | 100 (v7, take E) | 15 before take E |
| PP-06 Percy | 52 | 96 (v4) | 32 |
| PP-15a Credits Kill | 71 | 97 (v2) | no row |
| PP-15b Credits Spare | 61 | 99 (v3) | no row |
| Boarding | 90 | 100 (v3) | 28 |

PP-02 is the weakest cue on the two measures together once PP-05's take E exists: it holds the
lowest hook ceiling of the cue set whose other takes sit at 96 to 100, and its ear row is the
second lowest in the ledger.

## The defect v5 fixes

v4 composes 92 and then renders from `pp_drive_v4_humanized.mid` at 85. `tools/humanize.py` adds
ornaments and grace notes and drops motif coverage 62 to 52 percent, so the meter was grading a
MIDI no listener hears:

    pp_drive_v4.mid            92 / 100
    pp_drive_v4_humanized.mid  85 / 100   (this is the file the render came from)
    pp_drive_v5.mid            93 / 100   (this is the file the render comes from)

v5 moves the human touch inside the score instead of a post pass: delayed vibrato (22 cents,
after one eighth, on notes of three eighths or longer) is written into the score's `voices:
vrc6_pulse_a` block, which `tools/arrange.py` emits as pitch bend, so no onset moves and the
number that scores is the number that renders. The pedestal half `P` (tonic twice, one step down)
replaces fifteen bare held notes, which takes contour from 8.3 to 8.9 of 10.

## The score table, before and after

| criterion | v4a, scored MIDI | v4a, humanized (rendered) | v5a, scored = rendered |
| --- | --- | --- | --- |
| motif coverage | 20.0 (62%) | 17.3 (52%) | 20.0 (60%) |
| motif returns | 12.0 (36) | 12.0 (28) | 12.0 (36) |
| hook cell | 10.0 | 10.0 | 10.0 |
| steps over leaps | 12.0 | 12.0 | 12.0 |
| leaps per motif | 8.0 | 8.0 | 8.0 |
| variation on the third return | 8.0 (67%) | 3.2 (100% same) | 8.0 (67%) |
| range | 8.0 | 8.0 | 8.0 |
| repeated pitch | 6.0 | 6.0 | 6.0 |
| contour | 8.3 (30/36) | 8.6 (24/28) | 8.9 (32/36) |
| loop length | 0.0 (125 bars) | 0.0 (125 bars) | 0.0 (125 bars) |
| **total** | **92** | **85** | **93** |

Loop length is not this take's to fix: 125 bars of 3/4 at 126 bpm is 178.571 s on
`data/title_timing.json`, and every cut in the cue is placed against it. It costs 6 points and
nothing at the mix.

The four remaining contour misses are the phrases that open on a bare rising half (the first cell,
the K statement at bar 74, and the two DIS-02 neighbour bars), and three attempts to close them
were measured and rejected, not guessed:

| attempt | what it does | score |
| --- | --- | --- |
| pedal half in bar 1 | a pickup before the first cell | 93, contour still 8.9 (the meter reads the phrase from bar 2, so the pickup is not in it) |
| pedal half in bar 2 | the pickup inside the phrase | 84, coverage 52 percent: the pedal changes which 2 bar segment the meter detects as the motif |
| nothing further | keep v5a as built | 93, contour 8.9 |

94 is the ceiling this cue can reach with its 125 bar grid (6 of 100 is loop length and cannot be
bought back), so v5a is one point under the ceiling.

## The card's list, with its evidence

- Leitmotifs K Z P H: the `LITERAL` table and the leitmotif bars of `PLAN` are unchanged from v4,
  so K is literal in A minor at bars 5, 6 and 74, Ki at 13, K in C at 34, Z in C at 26 and 28,
  P in E minor at 60, 61, 64, 65 and 98 and in A minor at 114, 115, H at 17, 18, 38, 39, 94, 95
  and 123. The pedal half only replaces bars that were a bare held note, never a leitmotif bar.
- Drums vary every 4 and 8 bars: `drive_v2.drum_bar` rewrites the noise and dpcm tracks after the
  arrange step, noise 289 to 382 notes and dpcm 66 to 73, with the two bar hole before each seam.
- Dissonance: DIS-02, the chromatic lower neighbour, at the rate `knowledge/MUSIC-DISSONANCE.md`
  allows, never on the first or last note of a K, Z, P or H statement.
- Humanize: in score (delayed vibrato, and arrange.py's envelopes and duty per section), not a
  jitter pass. A `--onset-frames 0` humanize.py pass was measured and it still costs 10 points
  (93 to 83) because it adds grace notes and a mordent, so it is not used. Recorded, not gated.
- 126 bpm, 3/4, 125 bars: unchanged, `data/title_timing.json`.
- Chip limits: 8 voices in the arranged MIDI, noise and dpcm hold one pitch at a time.

## Checks run

    python assets/audio/pp_drive_v5/build_pp_drive_v5.py v5a --render

- exit 0; `hook_report_v5.json` and `hook_report_render_v5.json` both 93 of 100.
- `render_chip.py`: 178.563 s, 44.1 kHz, mono, peak -1.00 dBFS, rms -15.94 dBFS, renderer v2,
  soft limiter.
- Loop seam, bar joins on the WAV: A to A step across the join 288 against a max step inside of
  11614 (0.02); B to B 1129 against 15574 (0.07). Both clean.
- Loop edge, from `pp_drive_v5_loop.json`: max jump 158 samples against head peak 290 and tail
  peak 772, loop points 0 to 7874643, no splice needed.
- Ear loop: NOT run. `tools/ear_critic.py` answered "not configured: GEMINI_API_KEY is not set in
  the environment" in this worker's shell, and the two ways to put it there (a key file, or
  fetching the user environment variable) are both refused in this unattended run. So the four
  round ear loop the card asks for is unplayed, and the improvement claimed here is the meter's
  number plus the seam, not the ear's. Q: for gamedev, whether the ear pass should run in a
  worker that has the key exported.

## To adopt it

`data/audio.json` still points PP-02 at `pp_drive_master1`, which is a loudness master of
`pp_drive_v2.ogg`. v5 is a different composition of the same film grid, so adopting it is a row
edit and a re-master through `tools/final_mix.py`, not this lane's to make. Q: for gamedev.
