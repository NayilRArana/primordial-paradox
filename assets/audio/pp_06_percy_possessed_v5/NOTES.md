# PP-06 "Percy, Possessed", take E (`pp_06_percy_possessed_v5`): the one leap the boss cell was missing

Card t_1f112e10 (AUTO-MUSIC-NEXT, musician lane), built 2026-11-13 14:21 local.
Recipe `percy4` (`percy_v4`) in `tools/counterpoint/final_cues.py`, built with
`python tools/counterpoint/final_cues_build.py --cue percy4 --asset-dir assets/audio/pp_06_percy_possessed_v5`.
Nothing earlier was touched: `pp_06_percy_possessed` (shipped), `_v2`, `_v3` and `_v4` are
unchanged, and so are `data/audio.json` and `data/ear_ledger.csv`. This folder adds take E as a
new version suffix.

## Why this cue

Every `.mid` under `assets/audio/` was scored with `tools/hook_score.py` (153 files) before this
take. Best take per cue family, highest scoring file in the family:

    pp_04_fight_baroque          88   (v5 and v8 both 88; stuck: contour needs new motif pitches)
    pp_02_drive                  93   (v5; capped at 94 by the 125 bar film grid)
    pp_06_percy_possessed        96   (v4)
    pp_15a_credits_kill          97   (v2)
    pp_01_title                  98   (v12)
    everything else             100   (PP-03 harbor and quay storm, PP-04 navy, PP-05, PP-15b,
                                      PP-17, PP-18, pp_arrival, pp_fight)

PP-06 is the lowest cue whose remaining points are reachable without rewriting a leitmotif: the
fight cue at 88 loses 7.5 of 10 on contour, and contour is measured on the 12 pitches of
`FIGHT_SUBJECT`, which is the project leitmotif compressed from 3/4 into two bars. Take D of
PP-06 lost one criterion only, `leaps per motif 4.0 / 8` with 0 leaps, where the grammar asks
for exactly one. It is also the delivered boss cue (shipped MIDI 52 of 100) that the player hears
for the whole fight.

## The score table, before and after

`tools/hook_score.py`, same tool, same grammar (`knowledge/MUSIC-HOOK-GRAMMAR.md`), melody track
`vrc6 pulse a`, same 32 bars.

| file | bars | score |
| --- | --- | --- |
| pp_06_percy_possessed.mid (shipped) | 48 | 52 |
| pp_06_percy_possessed_v2.mid | 48 | 66 |
| pp_06_percy_possessed_v3.mid | 48 | 88 |
| pp_06_percy_possessed_v4.mid (previous best, take D) | 32 | 96 |
| **pp_06_percy_possessed_v5.mid (this take)** | **32** | **100** |

Per criterion, take D against take E:

| criterion | weight | take D v4 | take E v5 |
| --- | --- | --- | --- |
| motif coverage | 20 | 20.0 (135%) | 20.0 (74%) |
| motif returns | 12 | 12.0 (21) | 12.0 (12) |
| hook cell | 10 | 10.0 (2/2/2/2/4, 30 times) | 10.0 (2/2/2/2/4, 30 times) |
| steps over leaps | 12 | 12.0 (89% of 9, 0 leaps) | 12.0 (78% of 9, 1 leap) |
| leaps per motif | 8 | **4.0 (0 leaps)** | **8.0 (1 leap)** |
| contour | 10 | 10.0 (21 of 21 pedal) | 10.0 (12 of 12 pedal) |
| variation on the third return | 8 | 8.0 (70%) | 8.0 (80%) |
| range | 8 | 8.0 (8 semitones) | 8.0 (8 semitones) |
| repeated pitch | 6 | 6.0 | 6.0 |
| loop length | 6 | 6.0 (32 bars) | 6.0 (32 bars) |
| **total** | **100** | **96** | **100** |

## What changed in the music

One pitch in the second bar of the two bar cell, and one in the dressed variant. Everything the
cue sheet pins is take D's: E minor then the minor third up for four units, 3/4, 150 bpm, 32 bars
(38.400 s), the same chord plan `Em G | Em | G Em | B ...`, the same waltz bass, the same 4 and
8 bar drum rungs, the same delayed vibrato on the lead.

    bar 1:  B4 B4 A4 B4 C5      the pedal B, the turn down, the peak C5     (unchanged)
    bar 2:  B4 G4 C5 B4 A4      was B4 G4 A4 B4 A4: step 6, A4 up to C5
    varied: B4 G4 C5 B4 G4      was B4 G4 A4 B4 G4: the close falls to the third

G4 up to C5 is a fourth, five semitones, which is the one leap the grammar asks for; every other
interval in the cell is a step (78 percent steps, over the 65 percent floor). The cell still sits
inside the same five semitone window, G4 to C5, and still holds B4 three times, so every return
keeps reading as a pedal (12 of 12) and the rhythm cell 2/2/2/2/4 is untouched. In musical terms
the boss phrase now surges once at the fourth bar of each unit instead of walking every note; the
tide cell is recognisable by its pedal and its rhythm, and those are unchanged.

`knowledge/MUSIC-DISSONANCE.md` is not touched by this edit: the passing C5 sits on a weak step
over Em and over G, no chromatic material is added, and the cue gate counts 0 raw clashes on a
strong beat.

## Checks, from build_report.json

- cue gate: **PASS**, exit 0, `G1 CP-01 raw clashes on a strong beat: 0   G2 CP-09 parallel
  perfect intervals: 0`, 564 notes, 32 bars.
- key: declared E minor, MIDI top E minor (0.911, G major second 0.725), decoded audio top E
  minor (0.575, B minor second 0.565). Take D measured the same way, so the key did not move.
- tempo: declared 150, measured 149.83 (kick band) and 149.95 (full band).
- loop seam: **clean**, wrap jump -63.7 dBFS against a -7.54 dBFS step reference, level delta
  -1.8 dB, loop 0 to 1693440 samples (38.400 s).
- periodic: max absolute difference between passes 0.0, RMS difference -180.0 dB.
- loudness: -14.05 LUFS integrated, -1.23 dBTP true peak, mean -12.6 dB.
- `python -m pytest tests/test_audio.py -q` -> 29 passed, and
  `python -m pytest tests/test_hook_score.py tests/test_music_coverage.py -q` -> 19 passed.

## The ear loop, and why it is not in this report

`tools/ear_critic.py --dry-run` on the new MP3 says `key:     absent from GEMINI_API_KEY, a real
run would refuse`. No key file was opened and nothing was printed; a real call is refused, so the
four rounds the card asks for went to the deterministic meter, the cue gate and the tests.

## Not done

- `data/audio.json` was not touched. PP-06 still points at `pp_06_percy_possessed.ogg`, the 52
  point render. Adoption is gamedev's call, and the card's chain of command says gamedev's specs
  are never overridden.
- No `sync_art` and no `gen_project` were run, so the OGG is on disk and not an Included File.
- The fight cue at 88 was not chosen: its last 12 points need new pitches inside `FIGHT_SUBJECT`,
  which is the project leitmotif, and the two previous takes on it refused that trade on purpose.

## Q: for gamedev

PP-06 ships the 52 point MIDI. Takes D (96) and E (100) both sit on disk. Does take E replace
`pp_06_percy_possessed.ogg`? Key, tempo (150 bpm, the cue's own), 3/4, 32 bar loop and the chord
plan are unchanged from take D; only one lead pitch per cell statement moves.
