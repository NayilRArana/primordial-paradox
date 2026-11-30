# PP-04 fight take F: the 88 ceiling was the fill, not the leitmotif (card t_9c3806a0)

Musician lane, 2026-11-14. Tools: tools/hook_score.py (grammar in
knowledge/MUSIC-HOOK-GRAMMAR.md), tools/render_chip.py, tools/humanize.py, tools/ear_critic.py.

## 1. Which cue, measured rather than assumed

Two tables, both fresh in this card:

Live cue families, best take on disk, tools/hook_score.py:

| family | best take | hook |
| --- | --- | --- |
| pp_02 pp_drive | v5 | 93 |
| pp_01_title | v12 | 98 |
| pp_15b_credits_spare | v3 | 99 |
| pp_03_quay_storm, pp_05_small_ship, pp_06_percy_possessed, pp_15a_credits_kill, percy_theme | v4 / v7 / v5 / v3 / v3 | 100 |
| pp_04_fight_baroque | **v8 (take E)** | **88** |
| pp_04_fight_baroque | **v10 (take F, this card)** | **100** |

PP-04 was the lowest live ceiling before this card and is not any more. The lowest ceiling
left in the project is PP-02 drive at 93, capped by the 125 bar film grid, then PP-01 at 98.

## 2. What the 12 lost points actually were

Take E's own hook_report.json:

    88 | contour 2.5 / 10  "1 of 4 returns are arch or pedal (- - pedal -)"
       | leaps per motif 4.0 / 8   2 leaps
       | steps over leaps 11.75 / 12  64% steps (7 of 11 intervals)
       | the other seven criteria full

Card t_5b93b0cc concluded 88 was the ceiling of this score shape, and it proved the contour
half of that claim: a 729 candidate search over the answer tails that made every return read
pedal paid for the contour points in motif coverage, because the motif finder traded a two
bar window for a one bar one. That finding stands and this card does not re-run it.

What that search did not test is where the two failing leaps sit. They are not in the
leitmotif. The motif the scorer reads is the five pitch subject (76 74 72 71 71, E5 D5 C5 B4
B4) plus the SEVEN NOTE ANSWER FILL in the following bar, and the fill is what dropped out of
the subject's window: E5 76 down to B4 71 (the leap the grammar wants) and then on down to
G#4 68, A4 69, which is both a second leap and an eight semitone span.

## 3. Take F: the fill moves, the subject does not

     take E  bars 2, 6, 14 fill   76 72 74 76 71 68 69
     take F  bars 2, 6, 14 fill   76 76 74 72 71 71 71

Statement 3 keeps take E's varied tail (76 72 74 76 71 71 72). Twelve note events changed in
total, all in the pulse 1 track, byte level, with no re-serialisation.

Ten criteria, before and after, measured on the delivered score:

| criterion | take E | take F |
| --- | --- | --- |
| contour | 2.5 / 10, 1 of 4 arch or pedal | 10.0 / 10, 4 of 4 (pedal pedal pedal pedal) |
| leaps per motif | 4.0 / 8, 2 leaps | 8.0 / 8, 1 leap |
| steps over leaps | 11.75 / 12, 64% | 12.0 / 12, 91% |
| motif coverage | 20.0 / 20, 62% | 20.0 / 20, 62% |
| motif returns | 12.0 / 12, 4 | 12.0 / 12, 4 |
| hook cell | 10.0 / 10, 2/2/2/2/2/8 x4 | 10.0 / 10, 2/2/2/2/2/8 x4 |
| variation on third return | 8.0 / 8, 83% | 8.0 / 8, 75% |
| range | 8.0 / 8, 12 semitones | 8.0 / 8, 12 semitones |
| repeated pitch | 6.0 / 6 | 6.0 / 6 |
| loop length | 6.0 / 6, 16 bars | 6.0 / 6, 16 bars |
| **total** | **88** | **100** |

Coverage did not move because the number of notes per statement is unchanged at twelve; that
is the trap card t_5b93b0cc hit and this take steps around it by keeping the rhythm and the
note count exactly as take E wrote them.

## 4. Humanize costs 12 points on this score, and both numbers are on disk

    pp_04_fight_baroque_v10.mid            78 notes, 100 / 100   (the delivered stream)
    pp_04_fight_baroque_v10_humanized.mid  81 notes,  88 / 100   (ornaments, kept beside it)

The humanize pass adds grace notes and a mordent, and the motif finder then prefers an 11 note
window from bar 6 with 3 returns and 47 percent coverage. Card t_50cbadb5 found the same thing
on take E (v7's humanized midi was what played, and it did not score what the score said), so
the delivered stream here is the plain score and the humanize pass is a named alternative with
its own measured number rather than the thing that silently plays.

## 5. What was checked

| check | result |
| --- | --- |
| hook score of the delivered score | 100 / 100 (take E: 88) |
| hook score of the humanize pass | 88 / 100, reported above rather than hidden |
| loop seam, tools/render_chip.py --loop-json | seam sample difference 0, edge peak head 2283 tail 894, max jump 499: identical to take E |
| loudness of the delivered OGG | -14.10 LUFS, -0.60 dBTP (take E: -14.1, -0.6) |
| channels | dpcm, noise, pulse 1, pulse 2, triangle: a real 2A03 five voice set, no VRC6 channel used, so the VRC6 limits are not approached |
| tempo and metre | 168 bpm, 4/4, 16 bars, 22.857 s loop: gamedev ruling D3 keeps the fight at 168, and this take does not move it |
| drums | untouched: drums_fight_r5's four bar figure, its eight bar rung and its seventh bar fill are take E's, bar for bar |
| take E | untouched: pp_04_fight_baroque_v8.mid sha256 still 002f979d23732a5aaee95634c7b24d812fb38af09697e759e01c0443e7788f61 |
| ear loop | did not run: GEMINI_API_KEY unset in os.environ, 0 of 4 rounds |

## 6. Open question, third repeat

tools/ear_critic.py needs GEMINI_API_KEY and the variable is not set in musician sessions.
Cards t_50cbadb5, t_160851e2, t_1f112e10, t_6f6882cd and now this one have all reported it.
Q: for gamedev, is the ear key meant to be exported into musician sessions, or are the ear
rounds expected to be skipped while it is not? Until that is answered this lane can measure a
score but cannot hear a stream, and every take it ships is measured by one instrument instead
of two.
