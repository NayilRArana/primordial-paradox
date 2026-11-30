# PP-02 Drive, take v6: the same hook, moved out of the gate's refusal

Card t_e2731314 (AUTO-MUSIC-NEXT, musician), 2026-11-14, node CitadelArana. Clean room: this is
the lane's own composition on the project's own score, `assets/audio/pp_drive/score_pp_drive.yaml`.
`pp_drive/`, `pp_drive_v2/`, `pp_drive_v3/`, `pp_drive_v4/`, `pp_drive_v5/`, `pp_drive_v5_master/`
and the delivered `pp_drive_master1.ogg` are untouched by this card.

## Why this cue, again

Measuring is the only reason: `tools/hook_score.py` on the best take on disk for every live cue
family (160 `.mid` files scored, `out/hook_scan_2026-11-14c.json`), plus the newest ear `summary`
row per file read from `data/ear_ledger.csv`.

| family | best take on disk | hook |
| --- | --- | --- |
| pp_drive | pp_drive_v5 | 93 |
| percy_theme | percy_theme_v3 | 99 |
| pp_15b_credits_spare | pp_15b_credits_spare_v3 | 99 |
| every other live family | newest take | 100 |

PP-02 is the only live cue under 99. Its ear row (29 of 60, `pp_drive_master1`) is the joint lowest
in the ledger. Card t_71c5dea2 already showed 93 is this cue's ceiling on the meter: 6 of the 7
missing points are loop length, and a 125 bar cue on the film grid cannot be 8, 16 or 32 bars. So
the remaining headroom in PP-02 is not the hook, it is everything the counterpoint gate was
refusing.

## What the previous take could not do

`tools/counterpoint/cue_gate.py` on `pp_drive_v5.mid`:

    G1 CP-01 raw clashes on a strong beat: 67   G2 CP-09 parallel perfect intervals: 4
    M1a verdict FAIL (hard 343, soft 60, style 294), 896 raw clashes with 116 on a strong beat

That is a REFUSED cue, so v5 could not be landed no matter how good the composition is.

## The score table, before and after

All hook numbers are `tools/hook_score.py` on the named file. Gate numbers are `cue_gate.py`.

| file | hook | CP-01 open | CP-09 open | M1a hard | raw clashes (strong) |
| --- | --- | --- | --- | --- | --- |
| pp_drive_v2.mid, the composition the game plays today | 83 | not measured | not measured | not measured | not measured |
| pp_drive_v5.mid, previous take | 93 | 67 | 4 | FAIL 343 | 896 (116) |
| pp_drive_v6_stage1_clash.mid, clash pass only | 93 | 3 | 12 | FAIL 91 | 6 (0) |
| **pp_drive_v6.mid, final take** | **93** | **1** | **0** | **PASS 72** | **31 (9)** |

The hook is frozen, not approximated: the melody voice `vrc6 pulse a` is 448 notes, and all 448 are
identical between v5 and v6, same onsets, same lengths, same pitches. The meter reads the same 93
because it is reading the same melody.

## How v6 was made

1. `tools/counterpoint/repair.py` (accompaniment only, hook frozen, A minor with the raised leading
   tone) from v5 to `pp_drive_v6_stage1_clash.mid`, 8 rounds:

        round 1: 896 raw clashes, 116 on a strong beat      applied 631 edits
        round 4:  10 raw clashes,   0 on a strong beat      applied 4 edits
        round 8:   6 raw clashes,   0 on a strong beat      applied 0 edits
        raw clashes 896 -> 6, strong 116 -> 0

2. That pass fixes clashes by moving the bass, which grows the parallel perfect intervals from 4 to
   12, so a second, purpose-written pass moves only the note that forms the parallel and judges each
   candidate with the project's own engine (`rules.load_score` + `rules.analyse`), accepting a move
   only when the CP-09 plus CP-01 count falls:

        round  1: CP-09 12  CP-01 3  hard 91
        round 16: CP-09  1  CP-01 1  hard 74
        round  2 (widened candidate set): CP-09 0  CP-01 1  hard 72

   The script is `fix_parallels_v6.py` in this folder; its two runs wrote
   `parallels_report_v6.json` and `parallels_report_v6_r2.json`.

## What is left, measured and named

One CP-01 survives, and one only: bar 81 beat 1.0, `G5` in `vrc6 pulse a` is dissonant against
`pulse 1` and `pulse 2` on a strong beat and leaves to `E5` instead of resolving. Both of those
voices hold through that tick rather than attacking on it, so the pass had no onset to move, and
moving either one alone leaves the other clash standing. The melody is frozen by the card, so the
repair belongs to `pulse 1`/`pulse 2` at bar 81 and not to this pass.

## The ear loop did not run

`tools/ear_critic.py` needs `GEMINI_API_KEY`. An `os.environ` check in this session reports
`GEMINI_API_KEY unset`; the key is read from the process environment only, never from a file, and
never printed. No ear round was played, and no ear score for v6 exists. This is the third card in
a row that hit the same wall (t_50cbadb5, t_5b93b0cc, t_71c5dea2).

## Seam

Not measured on audio: this take is not rendered. The MIDI edit moves pitches only, and the melody's
onsets and lengths are byte identical to v5, but an audio seam claim needs a render and this card
did not produce one. `pp_drive_v5_master/NOTES.md` holds the measured `clean` seam for the v5 audio,
and that number does not transfer to a score whose accompaniment pitches moved.

## Files

    pp_drive_v6.mid                 the take, 93 / 100 hook, gate CP-01 1, CP-09 0
    pp_drive_v6_stage1_clash.mid    the clash-repair stage, kept so the second pass is repeatable
    pp_drive_v6_stage2_par.mid      the second pass's input, kept for the same reason
    repair_report_v6.json           896 -> 6 raw clashes, with every edit it made
    parallels_report_v6.json        first parallels run, CP-09 12 -> 1
    parallels_report_v6_r2.json     second run, CP-09 1 -> 0
    fix_parallels_v6.py             the parallels pass, judged by rules.analyse
