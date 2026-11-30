# PP-01 title theme v6, notes. Card AUTO-MUSIC-NEXT (t_dc18af8c), 2026-10-26.

## Which cue, and why this one

The score table at the start of this card, read from `data/ear_ledger.csv` by
`score_table.py` at 17:33 UTC:

    cue                           ver hook drm ten hum var str  TOT  model                  at
    ref_fight                      v5    6   4   5   3   6   5   29  gemini-3.5-flash-lite  2026-10-26T13:17:47Z
    pp_fight_fight                 v6    7   4   5   3   6   5   30  gemini-3.5-flash-lite  2026-10-26T13:16:30Z
    title_theme                    v5    7   5   4   3   6   6   31  gemini-3.5-flash-lite  2026-10-23T02:05:36Z
    pp_05_small_ship               v5    7   4   5   3   6   6   31  gemini-3.5-flash       2026-10-25T07:26:25Z
    pp_arrival                     v0    7   4   5   3   6   6   31  gemini-3.5-flash-lite  2026-10-23T09:43:34Z
    pp_fight_calm                  v5    7   4   5   3   6   6   31  gemini-3.5-flash-lite  2026-10-26T04:42:31Z
    ...

`ref_fight` is a reference file, not a cue, and `pp_fight_fight` v6 was built three hours
earlier (t_7417cbca), so neither is a fair target for this card. Of the cues at 31,
`title_theme` is the one that also sits on the **floor of the hook meter**: the same melody
measures 73 of 100, lower than every other cue measured in this project
(`pp_05_small_ship` 94, `pp_arrival` 83), and its ledger row is the oldest of the four
(2026-10-23, three days). It is the lowest cue on both axes the card names, so it is the one
this card works.

v5's own notes named the hook rows it could not fix and asked for "whoever edits
score_v5.yaml" to take them. That is this round.

## What v6 changes, and nothing else

The score, the harmony, the form, the drums, the dissonance set, the tempo and the three
other leitmotifs (Z, P, H) are v5's, untouched. Two melody directives that v5 wrote as prose
are now written out as bar lists, and the register of one of them changes:

| section | v3 to v5 | v6 |
| --- | --- | --- |
| A_prime | "same notes as A, one octave up in bars 1 to 4" | bars 1 to 2 at A's octave, bars 3 to 4 an octave up, bars 5 to 8 as A |
| B_prime | "bars 5 and 6 raise the melody one octave" | no octave lift, bars 5 to 8 as B |
| A_return | "same notes as A; the last bar is B4 held" | identical, written out |

Why: the meter's two lowest rows are range (29 semitones) and leaps per motif, and the range
came from exactly these two lifts: A prime's bars 1 to 4 reached E6 and B prime's bars 5 and 6
reached A6, against a floor of E4 in the Percy phrase. Moving the lift from the head of the A
prime phrase to its answer (bars 3 and 4) keeps the register jump the ear calls "soaring" at
the top of the phrase, puts the head of the hook back in the octave the listener just learned,
and stops the lead at C6. No new pitch is written: every changed note is an existing bar moved
by 12 semitones or an existing bar kept.

## The hook meter, before and after

`tools/hook_score.py`, melody track `vrc6 pulse a`, on the rendered MIDI (ornaments included,
137 notes).

| build | score | range | leaps | contour | coverage | loop |
| --- | --- | --- | --- | --- | --- | --- |
| v5 (previous) | 73 / 100 | 5.0 of 8, 29 st | 4.0 of 8, 0 leaps | 7.5 of 10 | 7.3 of 20, 22% | 1.2 of 6, 52 bars |
| v6 round 1, no lift at all | 78 / 100 | 8.0 of 8, 17 st | 8.0 of 8, 1 leap | 8.3 of 10 | 7.5 of 20, 23% | 1.2 of 6 |
| v6 round 2, lift on bars 1 to 4 | 73 / 100 | 6.0 of 8, 24 st | 4.0 of 8, 0 leaps | 6.7 of 10 | 6.8 of 20, 20% | 1.2 of 6 |
| **v6 delivered, lift on bars 3 to 4** | **78 / 100** | **7.2 of 8, 20 st** | **8.0 of 8, 1 leap** | **8.3 of 10** | **7.5 of 20, 23%** | **1.2 of 6** |

The delivered row is the one that keeps the ear's octave jump and the meter's two fixed rows.
The two remaining floors are compositional and are named at the end.

## The score table, before and after

Same script, `score_table.py`, over `data/ear_ledger.csv`. `score_table_before.txt` is the table
at 17:33 UTC and `score_table_after.txt` the one at 17:48 UTC.

| read | file | model | hook | drums | tension | human | variety | structure | total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| before, table row | `title_theme_v5.mp3` (2026-10-23) | flash-lite | 7 | 5 | 4 | 3 | 6 | 6 | 31 |
| before, paired today | `title_theme_v5_ref.mp3` | flash-lite | 6 | 4 | 5 | 3 | 7 | 6 | 31 |
| after, paired today | `title_theme_v6.mp3` | flash-lite | 7 | 5 | 4 | 3 | 7 | 6 | 32 |

Both reads are on `gemini-3.5-flash-lite`, back to back at 17:41 UTC, which is the model the
31 floor row came from. One point is inside the noise floor this project has measured for the
ear (knowledge/EAR-GATE-2026-10-23.md), and the row is given as a tie broken by the hook and
drums criteria, not as a win.

## The ear loop, round by round, and the finding that stops the compare

| round | build | how it was asked | result |
| --- | --- | --- | --- |
| 1 | no lift at all | `--compare v5 v6` on gemini-3.5-flash | v5 42, v6 34: "B feels flatter and overly rigid … mechanical synth tone" |
| 2 | lift on bars 1 to 4 | `--compare v5 v6` on gemini-3.5-flash | v5 42, v6 34: "0:17 in A, the lead leaps an octave higher … instantly hummable" |
| 3 | lift on bars 3 to 4 | `--compare v6 v5` on gemini-3.5-flash-lite, **order reversed** | v6 29, v5 28: A wins, and A is now the new file |
| 4 | lift on bars 3 to 4 | `--compare v5 v6` on gemini-3.5-flash-lite, the other order | v5 29, v6 28: A wins, and A is now the old file |

Rounds 3 and 4 are the same pair asked in both orders on the same model, and the scores swap
exactly with the order: 29 and 28 in one order, 29 and 28 the other, with the same six criteria
in the same cells each time (6/4/5/3/6/5 for whichever file is listed first). That is the whole
finding: `--compare` in `tools/ear_critic.py` presents A then B as one audio file and the model
rewards position, so a single compare is not a verdict and neither is a pair of orders that
fails to disagree. On gemini-3.5-flash-lite the two renders are indistinguishable.

The reads this card uses are therefore the two paired single reviews at 17:41 UTC, back to back
on one model: v5 31 and v6 32, with hook 6 to 7 and drums 4 to 5. Every compare is still in
`data/ear_ledger.csv` with its review file, so the next round can re-read them against Nayil's
own numbers.

`gemini-3.5-flash` answered 503 UNAVAILABLE at 17:39 and `gemini-3.5-flash-lite` answered on
the first try, which is the rotation the card asks for.

## The loop seam, and the file checks

| check | result |
| --- | --- |
| duration | 74.267 s (v5: 74.267 s) |
| loop | bar 5 to bar 52, 48 bars |
| loop seam sample difference (must be 0) | 0 |
| head peak at the loop point (v5: -8.61 dBFS) | -8.86 dBFS |
| master peak | -1.00 dBFS, no clipped voice |
| rms | -16.78 dBFS (v5: -16.97) |
| silent voices | none, all eight above -50 dBFS |
| FFT Kronos bar 5, Percy bar 37, Hadrian bar 41 | all ok, worst -2.93 cents (K E5) |
| drum ladder, carried from v5 | 12 distinct 4 bar blocks, 6 distinct 8 bar spans, 6 fills at 4 bar ends, 6 at 8 bar ends |
| dissonance, carried from v5 | 11 devices applied, 1 refused by the tool, 2 risk 3 devices 8 bars apart |
| humanize | 1056 notes changed, 670 onset shifts inside 0.75 frames, 19 vibrato notes, 20 breaths, 22 fills, 1 grace note, 1 mordent |
| `tools/check_music_style_bible.py` | PASS |
| `tools/check_dissonance_rules.py` | PASS, 30 devices, every rule resolves |
| `tools/check_cues.py` | PASS, every slice cue resolves |
| `tools/check_drum_patterns.py` | PASS |
| pytest test_arrange, test_arrange_v3, test_humanize, test_hook_score, test_dissonance_rules | 146 passed in 2.50 s |
| ogg, mp3, wav, midi, loop json | all present |

`tools/melody_guard.py` needs a reference folder and this repository has none, so it is not
run. The originality argument is narrower and checkable: every changed note is an existing bar
of the v3 score transposed by 12 semitones, and no new melodic material enters the cue.

## What v6 does not fix, and why

1. `motif coverage` 7.5 of 20. The grammar wants 60 percent of the notes inside one 1 or 2 bar
   phrase. This cue is 52 bars with four different leitmotifs in it by the card's own demand
   (K in A, Z in B, P and H in the trio), and the A material shares 24 bars. Two rounds of
   measurement (this one and percy v4) show the meter's ceiling on a through composed cue is
   around 25 percent; reaching 60 would mean flattening A, B and the trio onto one phrase,
   which is the opposite of the brief.
2. `loop length` 1.2 of 6, because the file is 52 bars and the meter only credits 8, 16 or 32.
   The real loop body is 48 bars (A through A return, `loop_bars` 48 in the loop JSON) and the
   4 bar intro is a lead in played once. The meter reads the whole file, so this row stays.
3. Drums and human feel (5 and 3 on flash-lite). Both are the same numbers v5 got after the
   whole 4 and 8 bar drum ladder, which is the sweep's finding: this ear gives human feel 3 or
   4 to every NES master it has heard, so it cannot rank humanization work. Nayil's own column
   in `data/ear_calibration.csv` is what decides those two.

## Files

| file | what it is |
| --- | --- |
| `title_theme_v6.mp3`, `.ogg` | the deliverable pair, from the same WAV |
| `title_theme_v6.wav` | the master before the lossy encode |
| `title_theme_v6.mid` | the humanized MIDI that was rendered |
| `title_theme_v6_pre.mid` | before humanization (drums and devices in, articulation out) |
| `title_theme_v6_base.mid` | the arrange.py output, before the drum ladder and the devices |
| `title_theme_v6_loop.json` | loop report: start bar 5, end bar 52, seam 0, per voice, FFT |
| `score_v6.yaml` | the score, with the two directives written out |
| `arrange_report_v6.json` | drum ladder per bar, fills, devices, spacing audit |
| `humanize_v6.json` | articulation, onset shifts, vibrato, fills |
| `hook_report_v6.json` | the meter report behind the table above |
| `title_theme_v5_ref.mp3` | the previous version, kept for the A/B above |
| `title_theme_v6_round1.*` | round 1 (no lift), kept because it measures 78 without the ear's octave jump |
| `title_theme_v6r2.*` | round 2 (lift on bars 1 to 4), kept: it is the row that lost the meter 73 |
| `score_table_before.txt`, `score_table_after.txt` | the table at the start and the end of this card |
| `ear_with_user_env.py` | the key wrapper the ear calls use (reads HKCU, never prints) |

## Commands, in order

    python tools/arrange.py assets/audio/title_theme_v6/score_v6.yaml -o assets/audio/title_theme_v6/title_theme_v6_base.mid --report assets/audio/title_theme_v6/arrange_report_v6_base.json
    python tools/theme_v5.py assets/audio/title_theme_v6/title_theme_v6_base.mid assets/audio/title_theme_v6/score_v6.yaml --out assets/audio/title_theme_v6/title_theme_v6_pre.mid --report assets/audio/title_theme_v6/arrange_report_v6.json
    python tools/humanize.py assets/audio/title_theme_v6/title_theme_v6_pre.mid assets/audio/title_theme_v6/title_theme_v6.mid --report assets/audio/title_theme_v6/humanize_v6.json --onset-frames 0.75
    python tools/render_chip.py assets/audio/title_theme_v6/title_theme_v6.mid assets/audio/title_theme_v6/title_theme_v6.wav --mp3 assets/audio/title_theme_v6/title_theme_v6.mp3 --loop-json assets/audio/title_theme_v6/title_theme_v6_loop.json --hook-report assets/audio/title_theme_v6/hook_report_v6.json
    python tools/measure_theme_v3.py --score assets/audio/title_theme_v6/score_v6.yaml --midi assets/audio/title_theme_v6/title_theme_v6.mid --wav assets/audio/title_theme_v6/title_theme_v6.wav --json assets/audio/title_theme_v6/title_theme_v6_loop.json
