# PP-04 fight: the 88 ceiling measured, not asserted (card t_5b93b0cc)

Musician lane, 2026-11-13. Read only on every delivered file: no stream, no
`data/audio.json` row, no `data/ear_ledger.csv` row was written or changed by this card.

## 1. What this card found before choosing a cue

Every `.mid` under `assets/audio/` was scored with `tools/hook_score.py` (155 files), and the
newest `summary` row per file was read from `data/ear_ledger.csv` (299 rows). Two tables, both
read the same way: the same tool, the same grammar (`knowledge/MUSIC-HOOK-GRAMMAR.md`).

Hook ceiling per live cue family (highest take on disk):

| family | best take | hook |
| --- | --- | --- |
| pp_04_fight_baroque | `v8` | 88 |
| pp_drive | `v5` | 93 |
| pp_01_title | `v12` | 98 |
| pp_15b_credits_spare | `v3` | 99 |
| percy_theme | `v3` | 99 |
| pp_03_harbor, pp_03_quay_storm, pp_04_navy_sailors, pp_05_small_ship, pp_06_percy_possessed, pp_15a_credits_kill, pp_arrival, pp_boarding | newest take | 100 |

`title_theme*` (best 78), `hadrian_theme` (81), `baroque_demo` (49) and `render2_demo` (44) are
not live cues: no row in `data/audio.json` names them and no script plays them, so they are not
candidates.

The other measure, and the one nobody has closed: the score of the stream the game actually
names in `data/audio.json` `delivered_file`, scored from the `.mid` beside it.

| cue | delivered stream | scored on its own midi | best take in the family |
| --- | --- | --- | --- |
| PP-03 | `pp_03_quay_storm/pp_03_quay_storm.ogg` | 51 | 100 (`v4`) |
| PP-06 | `pp_06_percy_possessed/pp_06_percy_possessed.ogg` | 52 | 100 (`v5`) |
| PP-15b | `pp_15b_credits_spare/pp_15b_credits_spare.ogg` | 61 | 99 (`v3`) |
| PP-05 | `pp_05_small_ship/pp_05_small_ship.ogg` | 67 | 100 (`v7`) |
| PP-15a | `pp_15a_credits_kill/pp_15a_credits_kill.ogg` | 71 | 100 (`v3`) |
| PP-01 | `pp_01_title/pp_01_title.ogg` | 73 | 98 (`v12`) |
| PP-17 | `pp_boarding_v2/pp_boarding_v2_humanized.ogg` | 100 | 100 |
| PP-02, PP-04, PP-18 | master folders, no `.mid` beside them | n/a | 93, 100, 100 |

Six of the seven cues that can be scored this way play a stream 27 to 49 points under their own
best take. That is the largest hook deficit in the project and it is a wiring row, not a
composition: every take above already exists, is rendered, and is untouched by this card.

## 2. The cue chosen, and what was measured on it

PP-04's fight cue is the lowest live family at 88, and its prior two takes wrote that 88 as a
ceiling "because the remaining 12 points are the leitmotif's own pitches". This card tested that
claim instead of repeating it. The leitmotif subject in the score is `FIGHT_SUBJECT`, five
pitches 76 74 72 71 71 (E5 D5 C5 B4 B4), a descending figure that spans exactly five semitones,
which is the grammar's `pedal_range_semitones: 5`.

The hook report on `pp_04_fight_baroque_v8.mid` reads contour 2.5 / 10, "1 of 4 returns are arch
or pedal (- - pedal -)". The four statements are pitch identical; they differ only in their
answer tail, where statements 1, 2 and 4 drop to G#4 A4 (68 69) and leave the pedal window
(68 to 76 is eight semitones), while statement 3 ends 71 72 and stays inside it. So the failing
criterion is the tail, not the subject, and the subject can stay byte for byte.

## 3. What was built, and why it is in this folder and not in a take folder

`pedal_take.py` patches only the six note pitch bytes of those three tails (a byte level patch,
so every delta, length and running status byte is the file's own), keeping each new tail inside
71 to 76. `pedal_search.py` then scored 729 tail combinations:

    candidates 729
    score distribution: {56: 54, 60: 180, 82: 162, 85: 309, 87: 24}

The best candidate reaches contour 10.0 / 10, "5 of 5 returns are arch or pedal (pedal pedal
pedal pedal pedal)", and it scores 87, one point BELOW the take it would replace:

    87 | motif 1 bar cov 0.32 | s1 (74, 76) s2 (74, 76) s4 (74, 76) | contour 10.0 | cov 10.68 | var 8.0
    pp_04_fight_baroque_v8.mid: 88 | motif 2 bar cov 0.62 | contour 2.5 | cov 20.0 | var 8.0

The seven and a half contour points it wins are paid for twice over in motif coverage, because
making the four statements agree on their tail lets the motif finder prefer a ONE bar window that
covers 32 percent of the notes instead of the TWO bar window that covers 62 percent. The single
uniform variant kept here as the record (`pp_04_fight_baroque_v9.mid`, all three tails 71 72)
scores 85 with a 26 percent one bar motif for the same reason.

So the ceiling claim is right about the number and wrong about the cause. Contour is NOT locked
by the leitmotif's pitches; it is locked by the motif finder, which trades a two bar window for a
one bar one the moment the answer tails stop differing. 88 stands as the ceiling for this score
shape and this card does not ship a take that scores lower than the take it would replace.

`pp_04_fight_baroque_v8` and every earlier take are untouched (v8's midi sha256 is
`002f979d23732a5aaee95634c7b24d812fb38af09697e759e01c0443e7788f61`).

## 4. The ear loop did not run

`tools/ear_critic.py` needs `GEMINI_API_KEY`. An `os.environ` check in this session (the key is
never read from a file, printed, or passed on a command line) reports `GEMINI_API_KEY unset`,
`GOOGLE_API_KEY unset`. The card's four rounds therefore could not run, which is the same wall
card t_50cbadb5 hit three hours earlier. Q: for gamedev, still open: is the ear key meant to be
exported into musician sessions, or are the ear rounds expected to be skipped when it is not?

## 5. Files

    pp_04_fight_baroque_v9.mid   the rejected probe, 3851 bytes, 85 / 100
    hook_report.json             its report
    pedal_take.py                the byte level patch (6 pitches, nothing else)
    pedal_search.py              the 729 candidate search behind section 3
