# AUTO-MUSIC-NEXT sweep, 2026-11-16 (card t_815fd6d1, musician lane)

## 1. What was measured

`tools/hook_score.py` was run in process over every `.mid` under `assets/audio/` that is not a
rejected take, a scratch candidate or a probe: **160 files, 160 scored**. The latest
`ok` summary row per file in `data/ear_ledger.csv` was joined to the delivered rows in
`data/audio.json` (**92 files have an ear summary**).

## 2. The hook score table, best take per cue family, weakest first

| hook | family | best take on disk | bars | weakest criterion |
| --- | --- | --- | --- | --- |
| 59 | title_theme_v5_melded | title_theme_v5.mid | 52 | motif coverage |
| 72 | spice | title_theme_v3_126_spice_d1.mid | 52 | motif coverage |
| 78 | title_theme | title_theme_v6.mid | 52 | motif coverage |
| 81 | hadrian_theme | hadrian_theme.mid | 32 | contour |
| 93 | pp_drive | pp_drive_v5.mid | 125 | loop length |
| 99 | percy_theme | percy_theme_v3.mid | 32 | contour |
| 100 | pp_03_quay_storm | pp_03_quay_storm_v4.mid | 32 | motif coverage |
| 100 | pp_06_percy_possessed | pp_06_percy_possessed_v5.mid | 32 | motif coverage |
| 100 | pp_15b_credits_spare | pp_15b_credits_spare_v4.mid | 32 | motif coverage |
| 100 | pp_03_harbor | pp_03_harbor_v3.mid | 32 | motif coverage |
| 100 | pp_04_fight_baroque | pp_04_fight_baroque_v10.mid | 16 | motif coverage |
| 100 | pp_05_small_ship | pp_05_small_ship_v7.mid | 32 | motif coverage |
| 100 | pp_fight | pp_fight_v3_calm.mid | 16 | motif coverage |
| 100 | pp_01_title | pp_01_title_v13.mid | 32 | motif coverage |
| 100 | pp_15a_credits_kill | pp_15a_credits_kill_v3.mid | 32 | motif coverage |
| 100 | pp_04_navy_sailors | pp_04_navy_sailors_v2.mid | 32 | motif coverage |
| 100 | pp_arrival | pp_arrival_v2.mid | 32 | motif coverage |
| 100 | pp_boarding | pp_boarding_v2.mid | 16 | motif coverage |

## 3. Delivered cue against its own best take

`data/audio.json` `delivered_file`, the hook score of the take that OGG was rendered from,
the best take in the same family, and the cue's latest ear total (six criteria, max 60).

| cue | delivered file | ear /60 | family best take | family best hook |
| --- | --- | --- | --- | --- |
| PP-01 | pp_01_title.ogg | - | pp_01_title_v13.mid | 100 |
| PP-02 | pp_drive_master1.ogg | 29 | - | - |
| PP-03 | pp_03_quay_storm.ogg | 31 | pp_03_quay_storm_v4.mid | 100 |
| PP-04 | pp_04_navy_sailors_master1.ogg | 33 | - | - |
| PP-05 | pp_05_small_ship.ogg | - | pp_05_small_ship_v7.mid | 100 |
| PP-06 | pp_06_percy_possessed.ogg | 32 | pp_06_percy_possessed_v5.mid | 100 |
| PP-15a | pp_15a_credits_kill.ogg | - | pp_15a_credits_kill_v3.mid | 100 |
| PP-15b | pp_15b_credits_spare.ogg | - | pp_15b_credits_spare_v4.mid | 100 |
| PP-17 | pp_boarding_v2_humanized.ogg | - | pp_boarding_v2.mid | 100 |
| PP-18 | pp_03_harbor_master1.ogg | 31 | - | - |

## 4. What the numbers say

- Every cue family whose music is a game cue has a take at 100 except `pp_drive` at 93, plus the
  retired `percy_theme` at 99 and the older `title_theme` chain (78), which PP-01 superseded.
- `pp_drive` 93 is a film grid: its takes are 125 bars and the hook grammar's `loop_length`
  criterion only pays 8, 16 or 32 bar multiples, so 6 of 100 points are unreachable without
  changing a gamedev-owned cut length.
- `pp_06` is the cleanest example of the spec ceiling: FINAL SCOPE 2026-11-03 fixes the boss
  theme at 48 bars, and a 48 bar take earns 3.0 of 6.0 on `loop_length` (the paid lengths are
  8, 16, 32 and multiples of 32), which caps every 48 bar take at 97. The 100 in section 2 is
  take v5 at 32 bars, a length the current scope does not use.
- `percy_theme_v4` 99 loses 1.0 on `contour` because 1 of its 10 returns is neither arch nor
  pedal. That theme is retired: `data/audio.json` PP-06 says it is "no longer registered".
- So no cue has hook headroom left that is this lane's to take. The remaining gap is between the
  take on disk and the take the game plays, section 3.

## 5. The ear loop, and why it did not run

`tools/ear_critic.py` was called on the best take and refused:

    not configured: GEMINI_API_KEY is not set in the environment

This session's environment carries PINE_SANDBOX_API_KEY and KAGGLE_API_TOKEN and no Gemini key,
so no ear round could be run without opening a key file, which the card forbids. The ear column
in section 3 is therefore the last recorded review per delivered file, not a new measurement.

## 6. Loop seam, from the take's own record

`pp_03_quay_storm_v4_loop.json` for the best-scoring live take: loop 32 bars, 
start sample 0, end sample 2116800,
`seam_sample_difference_first_second` 0.0,
method "three pass render, middle pass cut".

## 7. The two questions this card cannot settle

Q: for gamedev (row owner of `data/audio.json`): seven delivered cues still point at an older
take than the best one on disk (PP-01 73 vs 100, PP-03 51 vs 100, PP-05 67 vs 100, PP-06 52 vs
97, PP-15a 71 vs 100, PP-15b 61 vs 100, PP-18 63 vs 100). May those rows be re-pointed, and if
so may two of them be re-pointed only after an ear round on the new take?
Q: for Nayil: the Gemini key is not in this lane's session environment, so no AUTO-MUSIC-NEXT
card can run an ear round until it is exported there. Should it be exported, or should ear
rounds stay a manual step?
