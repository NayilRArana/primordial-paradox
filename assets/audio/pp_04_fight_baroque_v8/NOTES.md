# PP-04 fight cue, take E (`pp_04_fight_baroque_v8`): the score that plays is the score that was arranged

Card AUTO-MUSIC-NEXT (`t_50cbadb5`), musician lane, built 2026-11-13 06:20 UTC.
`pp_04_fight_baroque_v7` and every earlier take are untouched. This folder adds take E as a
new version suffix: the same music as take D, rendered from the arranged score instead of
from the humanized pass, which is the only version of this cue whose rendered file still
carried a defect.

## The cue picked, and the numbers that picked it

Every `.mid` under `assets/audio/` was scored with `tools/hook_score.py` (147 files) and every
`summary` row of `data/ear_ledger.csv` was read for the newest score per file. Hook ceiling
per cue folder, highest take:

| cue | best take, hook | cue | best take, hook |
| --- | --- | --- | --- |
| PP-01 Title | 98 (`v12`) | PP-06 Percy | 96 (`v4`) |
| PP-02 Drive | 93 (`v5`, this lane, 3 h earlier) | PP-15a Entropy | 97 (`v2`) |
| PP-03 Harbor | 100 (`v4`) | PP-15b Mercy | 99 (`v3`) |
| PP-03 Quay Storm | 96 (`v3`) | PP-17 Boarding | 100 (`v3`) |
| PP-04 Navy Sailors | 100 (`v3`) | PP-04 **fight** | **88 (`v7`)** |
| PP-05 Small Ship | 100 (`v7`) | | |

PP-04's fight cue is the lowest hook ceiling left in the project, ten points under the next
cue, and its ear rows are 29 of 60 on six renders and two Gemini models
(`pp_04_fight_baroque_v2` to `_v7`), which is the floor of the ledger for a full cue. The
hook meter is the only measure on this cue that still discriminates, so it is the one the
take answers.

## What take D did not fix, and what take E does

Take D (`v7`) composes 88 of 100 and then renders from `pp_04_fight_baroque_v7_humanized.mid`.
`tools/render_chip.py --humanize` writes grace notes and moves onsets, and the meter reads the
file that plays, not the score it came from:

    pp_04_fight_baroque_v7.mid            88 / 100   contour 2.5, hook cell 6 notes 4 returns
    pp_04_fight_baroque_v7_humanized.mid  86 / 100   contour 0.0, hook cell 6 notes 3 returns
    pp_04_fight_baroque_v8.mid            88 / 100   contour 2.5, hook cell 6 notes 4 returns
                                                      (this is the file the v8 stream renders)

So the cue as delivered to a listener scored 86, two points under its own arrangement, and the
post pass erased the one arch/pedal reading the motif had (1 of 4 returns to 0 of 4). Take E
renders the arranged score directly: no onset moves, the arch reading survives, and the
number that scores is the number that renders. This is the same render-path fault that
`pp_drive_v5` fixed for PP-02 three hours earlier, which is why it was checked here too.

## The score table, before and after

`tools/hook_score.py`, same tool and same thresholds for every row
(`knowledge/MUSIC-HOOK-GRAMMAR.md`): `leap_semitones: 5`, `step_semitones: 2`,
`pedal_range_semitones: 5`, `max_range_semitones: 18`.

| criterion | weight | take D, rendered file (`v7` humanized) | **take E, rendered file (`v8`)** |
| --- | --- | --- | --- |
| motif coverage | 20 | 20.0 (62% of 81) | **20.0 (62% of 78)** |
| motif returns | 12 | 12.0 (4) | **12.0 (4)** |
| hook cell | 10 | 10.0 (rhythm 2/2/2/2/2/7, 3 times) | **10.0 (rhythm 2/2/2/2/2/8, 4 times)** |
| steps over leaps | 12 | 11.8 (64% of 11) | **11.8 (64% of 11)** |
| leaps per motif | 8 | 4.0 (2 leaps) | **4.0 (2 leaps)** |
| contour | 10 | 0.0 (0 of 4 returns arch or pedal) | **2.5 (1 of 4)** |
| range | 8 | 8.0 (13 semitones) | **8.0 (12 semitones)** |
| repeated pitch | 6 | 6.0 | **6.0** |
| variation on the third return | 8 | 8.0 (62%) | **8.0 (83%)** |
| loop length | 6 | 6.0 (16 bars) | **6.0 (16 bars)** |
| **total** | 100 | **86** | **88** |

88 of 100 is the faithful ceiling for this cue and take E reaches it. The 12 points still on
the table are contour (7.5), the second leap (4.0) and 0.25 of the step ratio, and all three
are measured on the subject's own pitches: `FIGHT_SUBJECT` is the project's leitmotif
(`LEITMOTIF`, read out of `pp_01_title_v7.mid` bars 3 to 6) compressed from 3/4 into two bars
of 4/4. An arch and a single leap would mean new pitches inside the motif, which is exactly
what this card forbids ("leitmotifs K Z P H clear"). Take D said the same in
`pp_04_fight_baroque_v7/NOTES.md`; take E does not buy points by rewriting the theme, it
stops the render from giving them away.

## The seam and the level

    loop 16 bars | 1008000 samples | seam sample difference 0 | edge peak head 2283 tail 894
    duration 22.857 s | peak 29203 (-1.00 dBFS) | rms 6685.4 (-13.81 dBFS)
    delivered -14.10 LUFS / -0.60 dBTP   (target -14.0 LUFS, ceiling -1.0 dBTP)

The seam difference is 0 samples, which is what a loop point on the arranged score gives: the
humanized pass is what moved the tail off the head.

## The ear loop, and why it is not in this report

`tools/ear_critic.py` was called on the new stream and exited with
`not configured: GEMINI_API_KEY is not set in the environment`. This session has no key
exported, and the key is never printed, read from a file, or passed on a command line, so the
four rounds the card asks for could not run. Q: for gamedev, whether the ear key is meant to be
exported into musician sessions, or whether the ear rounds are expected to be skipped when it
is not.

The ear would not have separated these takes anyway: this cue's ear rows are identical
integers (6/4/5/3/6/5 = 29) across seven renders and two models, so it is saturated on this
material and carries no signal about the difference between 86 and 88.

## Files

    pp_04_fight_baroque_v8.mid          the arranged score the stream is rendered from (copy of v7's)
    pp_04_fight_baroque_v8.wav          2A03 + VRC6 render, 22.857 s, loop at 16 bars
    pp_04_fight_baroque_v8_master.wav   two pass loudnorm master
    pp_04_fight_baroque_v8.ogg          delivered stream, -14.10 LUFS / -0.60 dBTP
    pp_04_fight_baroque_v8.mp3          the same master as MP3 for the ear
    pp_04_fight_baroque_v8_loop.json    the loop measurement
    hook_report.json                    the 88 / 100 report behind the table above
    build_report.json                   render lines, loudness before and after
    build_pp_04_fight_v8.py             the build; refuses nothing, writes only this folder
