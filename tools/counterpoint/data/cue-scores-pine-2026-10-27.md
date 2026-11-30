# Cue scores on Pine: check.py over every cue under assets/audio

Card t_10d63d5b for t_944ef2b6, written 2026-10-27. Every number here is the output line of
`python tools/counterpoint/check.py CUE --quiet`, measured against `tools/counterpoint/calibration.json`
(the 20 work Bach table). The run was sharded over 3 Pine Computers:

- cand-0 on node pine-cua-pool-v3-hztsg: 3.47 s on the node, 77.4 s end to end
- cand-1 on node pine-cua-pool-v3-tw7q5: 5.77 s on the node, 103.0 s end to end
- cand-2 on node pine-cua-pool-v3-77pxb: 3.15 s on the node, 76.4 s end to end

| cue | verdict | hard | soft | style |
| --- | --- | --- | --- | --- |
| assets/audio/pp_drive/pp_drive_v3.mid | FAIL | 322 | 73 | 319 |
| assets/audio/pp_drive_v2/pp_drive_v2.mid | FAIL | 322 | 73 | 319 |
| assets/audio/pp_drive/pp_drive_v3_humanized_humanized.mid | FAIL | 314 | 55 | 321 |
| assets/audio/pp_drive_v2/pp_drive_v2_humanized_humanized.mid | FAIL | 314 | 55 | 321 |
| assets/audio/pp_04_navy_sailors_v2/pp_04_navy_sailors_v2.mid | FAIL | 291 | 14 | 40 |
| assets/audio/pp_04_navy_sailors_v2/pp_04_navy_sailors_v2_humanized.mid | FAIL | 291 | 15 | 40 |
| assets/audio/pp_04_navy_sailors_v3/pp_04_navy_sailors_v3.mid | FAIL | 291 | 13 | 41 |
| assets/audio/pp_04_navy_sailors_v3/pp_04_navy_sailors_v3_humanized.mid | FAIL | 291 | 14 | 41 |
| assets/audio/pp_drive_v4/pp_drive_v4.mid | PASS | 286 | 59 | 282 |
| assets/audio/pp_drive_v4/pp_drive_v4_humanized.mid | PASS | 284 | 48 | 282 |
| assets/audio/pp_03_harbor_v2/pp_03_harbor_v2.mid | FAIL | 280 | 36 | 65 |
| assets/audio/pp_drive/pp_drive.mid | FAIL | 277 | 69 | 148 |
| assets/audio/pp_04_navy_sailors/pp_04_navy_sailors.mid | FAIL | 275 | 19 | 10 |
| assets/audio/pp_03_harbor/pp_03_harbor.mid | FAIL | 240 | 39 | 32 |
| assets/audio/percy_theme_v3/percy_theme_v3.mid | FAIL | 221 | 34 | 68 |
| assets/audio/percy_theme_v4/percy_theme_v4.mid | FAIL | 221 | 34 | 68 |
| assets/audio/percy_theme_v2/percy_theme_v2.mid | FAIL | 193 | 31 | 70 |
| assets/audio/pp_03_harbor_v3/pp_03_harbor_v3.mid | FAIL | 179 | 10 | 37 |
| assets/audio/pp_03_harbor_v3/pp_03_harbor_v3_humanized.mid | FAIL | 178 | 12 | 37 |
| assets/audio/title_theme_v2/title_theme_v2.mid | FAIL | 177 | 29 | 100 |
| assets/audio/pp_03_harbor_v4/pp_03_harbor_v4.mid | FAIL | 169 | 10 | 37 |
| assets/audio/pp_03_harbor_v4/pp_03_harbor_v4b.mid | FAIL | 169 | 10 | 37 |
| assets/audio/pp_03_harbor_v4/pp_03_harbor_v4_humanized.mid | FAIL | 168 | 12 | 37 |
| assets/audio/pp_03_harbor_v4/pp_03_harbor_v4b_humanized.mid | FAIL | 168 | 12 | 37 |
| assets/audio/percy_theme/percy_theme.mid | FAIL | 149 | 32 | 47 |
| assets/audio/pp_arrival/pp_arrival.mid | FAIL | 149 | 23 | 32 |
| assets/audio/pp_fight/pp_fight_states.mid | FAIL | 139 | 24 | 37 |
| assets/audio/pp_arrival_v2/pp_arrival_v2.mid | FAIL | 131 | 22 | 46 |
| assets/audio/pp_arrival_v2/pp_arrival_v2_humanized.mid | FAIL | 131 | 22 | 46 |
| assets/audio/pp_fight/pp_fight_fight.mid | FAIL | 119 | 17 | 23 |
| assets/audio/pp_fight_v3/pp_fight_v3_states.mid | FAIL | 106 | 35 | 72 |
| assets/audio/pp_fight_v4/pp_fight_v4_states.mid | FAIL | 106 | 35 | 72 |
| assets/audio/pp_fight_v5/pp_fight_v5_states.mid | FAIL | 106 | 35 | 72 |
| assets/audio/pp_fight_v6/pp_fight_v6_states_humanized.mid | FAIL | 106 | 34 | 77 |
| assets/audio/hadrian_theme/hadrian_theme.mid | FAIL | 105 | 26 | 23 |
| assets/audio/pp_fight_v6/pp_fight_v6_states.mid | FAIL | 105 | 34 | 73 |
| assets/audio/pp_boarding_v2/pp_boarding_v2.mid | FAIL | 104 | 16 | 22 |
| assets/audio/pp_boarding_v2/pp_boarding_v2_humanized_humanized.mid | FAIL | 103 | 16 | 23 |
| assets/audio/pp_boarding/pp_boarding.mid | FAIL | 102 | 16 | 19 |
| assets/audio/title_theme_v5_melded/title_theme_v5.mid | PASS | 89 | 37 | 73 |
| assets/audio/title_theme_v3/spice/title_theme_v3_126_spice_d3.mid | PASS | 87 | 36 | 64 |
| assets/audio/pp_boarding_v3/pp_boarding_v3.mid | FAIL | 86 | 16 | 23 |
| assets/audio/title_theme_v3/spice/title_theme_v3_126_spice_d3_humanized.mid | PASS | 86 | 36 | 69 |
| assets/audio/pp_01_title_v8/pp_01_title_v8.mid | PASS | 85 | 46 | 96 |
| assets/audio/pp_boarding_v3/pp_boarding_v3_humanized.mid | FAIL | 85 | 16 | 24 |
| assets/audio/title_theme_v4/title_theme_v4_base.mid | PASS | 85 | 36 | 63 |
| assets/audio/title_theme_v5/title_theme_v5_base.mid | PASS | 85 | 36 | 63 |
| assets/audio/title_theme_v6/title_theme_v6_base.mid | PASS | 85 | 35 | 63 |
| assets/audio/title_theme_v6/title_theme_v6r2_base.mid | PASS | 85 | 36 | 62 |
| assets/audio/title_theme_v6/v6_probe.mid | PASS | 85 | 35 | 63 |
| assets/audio/pp_01_title_v7/pp_01_title_v7.mid | PASS | 84 | 46 | 95 |
| assets/audio/title_theme_v5_melded/title_theme_v5_medium.mid | PASS | 84 | 38 | 80 |
| assets/audio/pp_01_title_v6/pp_01_title_v6.mid | PASS | 83 | 45 | 94 |
| assets/audio/title_theme_v3/title_theme_v3.mid | PASS | 83 | 36 | 63 |
| assets/audio/title_theme_v3/title_theme_v3_126.mid | PASS | 83 | 36 | 63 |
| assets/audio/title_theme_v4/title_theme_v4_subtle_spice.mid | PASS | 83 | 37 | 69 |
| assets/audio/pp_01_title_v7/pp_01_title_v7_humanized.mid | PASS | 82 | 46 | 96 |
| assets/audio/pp_01_title_v6/pp_01_title_v6_humanized.mid | PASS | 81 | 45 | 97 |
| assets/audio/pp_01_title_v8/pp_01_title_v8_humanized.mid | PASS | 81 | 44 | 95 |
| assets/audio/title_theme_v3/spice/title_theme_v3_126_spice_d1.mid | PASS | 81 | 36 | 65 |
| assets/audio/title_theme_v3/spice/title_theme_v3_126_spice_d2.mid | PASS | 80 | 36 | 68 |
| assets/audio/title_theme_v4/title_theme_v4_medium_spice.mid | PASS | 80 | 37 | 71 |
| assets/audio/title_theme_v4/title_theme_v4_spicy_spice.mid | PASS | 80 | 37 | 71 |
| assets/audio/title_theme_v5/title_theme_v5_pre.mid | PASS | 80 | 37 | 70 |
| assets/audio/title_theme_v6/title_theme_v6_pre.mid | PASS | 80 | 36 | 69 |
| assets/audio/title_theme_v6/title_theme_v6r2_pre.mid | PASS | 80 | 37 | 69 |
| assets/audio/pp_fight_v2/pp_fight_v2_states.mid | FAIL | 78 | 24 | 67 |
| assets/audio/title_theme_v4/title_theme_v4_subtle.mid | PASS | 78 | 38 | 71 |
| assets/audio/title_theme_v4/title_theme_v4_spicy.mid | PASS | 77 | 42 | 76 |
| assets/audio/pp_01_title/pp_01_title.mid | PASS | 74 | 39 | 76 |
| assets/audio/title_theme_v4/title_theme_v4_medium.mid | PASS | 74 | 39 | 78 |
| assets/audio/title_theme_v5/title_theme_v5.mid | PASS | 74 | 39 | 76 |
| assets/audio/title_theme_v6/title_theme_v6.mid | PASS | 74 | 37 | 76 |
| assets/audio/title_theme_v6/title_theme_v6_round1.mid | PASS | 74 | 37 | 73 |
| assets/audio/pp_05_small_ship_v2/pp_05_small_ship_v2_raw.mid | FAIL | 73 | 5 | 8 |
| assets/audio/title_theme_v6/title_theme_v6r2.mid | PASS | 73 | 38 | 75 |
| assets/audio/pp_05_small_ship_v2/pp_05_small_ship_v2.mid | FAIL | 72 | 5 | 8 |
| assets/audio/pp_05_small_ship_v3/pp_05_small_ship_v3.mid | FAIL | 72 | 7 | 24 |
| assets/audio/pp_05_small_ship_v3/pp_05_small_ship_v3_raw.mid | FAIL | 72 | 7 | 24 |
| assets/audio/pp_05_small_ship/pp_05_small_ship.mid | FAIL | 68 | 4 | 7 |
| assets/audio/pp_fight_v3/pp_fight_v3_calm.mid | FAIL | 58 | 25 | 25 |
| assets/audio/pp_fight_v3/pp_fight_v3_calm_humanized.mid | FAIL | 58 | 25 | 25 |
| assets/audio/pp_fight_v4/pp_fight_v4_calm.mid | FAIL | 58 | 25 | 25 |
| assets/audio/pp_fight_v5/pp_fight_v5_calm.mid | FAIL | 58 | 25 | 25 |
| assets/audio/pp_fight_v6/pp_fight_v6_calm.mid | FAIL | 58 | 25 | 25 |
| assets/audio/pp_fight_v6/pp_fight_v6_calm_humanized.mid | FAIL | 58 | 25 | 25 |
| assets/audio/pp_fight_v3/pp_fight_v3_fight_humanized.mid | FAIL | 51 | 22 | 49 |
| assets/audio/pp_fight_v6/ref_v5_fight_humanized_humanized.mid | FAIL | 51 | 22 | 49 |
| assets/audio/pp_fight_v6/pp_fight_v6_fight_humanized.mid | FAIL | 50 | 21 | 50 |
| assets/audio/pp_fight_v2/pp_fight_v2_fight.mid | FAIL | 49 | 22 | 47 |
| assets/audio/pp_fight_v3/pp_fight_v3_fight.mid | FAIL | 49 | 22 | 47 |
| assets/audio/pp_fight_v4/pp_fight_v4_fight.mid | FAIL | 49 | 22 | 47 |
| assets/audio/pp_fight_v5/pp_fight_v5_fight.mid | FAIL | 49 | 22 | 47 |
| assets/audio/pp_fight_v6/pp_fight_v6_fight.mid | FAIL | 48 | 21 | 48 |
| assets/audio/pp_05_small_ship_v5/pp_05_small_ship_v5_humanized.mid | FAIL | 37 | 34 | 30 |
| assets/audio/pp_05_small_ship_v5/pp_05_small_ship_v5.mid | FAIL | 35 | 34 | 30 |
| assets/audio/pp_01_title_v9/pp_01_title_v9_humanized.mid | PASS | 33 | 40 | 55 |
| assets/audio/pp_01_title_v9/pp_01_title_v9.mid | PASS | 32 | 40 | 54 |
| assets/audio/pp_fight_v2/pp_fight_v2_calm.mid | FAIL | 30 | 5 | 20 |
| assets/audio/baroque_demo/baroque_demo.mid | PASS | 22 | 15 | 42 |
| assets/audio/pp_05_small_ship_v4/pp_05_small_ship_v4.mid | FAIL | 19 | 27 | 17 |
| assets/audio/pp_fight/pp_fight_calm.mid | FAIL | 19 | 12 | 13 |
| assets/audio/render2_demo/render2_demo.mid | FAIL | 15 | 4 | 5 |
| assets/audio/title_theme/title_theme.mid | FAIL | 12 | 13 | 12 |

Totals: 104 cue(s), 38 PASS, 66 FAIL, 0 not measurable.
